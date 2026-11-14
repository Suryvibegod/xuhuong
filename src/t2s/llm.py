"""Thin wrapper around the OpenAI-compatible Meta Model API: retries, rate limit, usage and cost accounting."""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field

from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI, RateLimitError
import openai.resources.chat.completions  # noqa: F401  load lazily-imported modules once, before worker threads
import openai.types.chat  # noqa: F401

# USD per 1M tokens: (input, cached input, output). Source: dev.meta.ai/docs/pricing-rate-limits, read 2026-11-11.
# The page does not say how reasoning tokens are billed; they are counted inside completion_tokens here,
# so every cost figure produced from this table is an estimate.
PRICES = {
    "muse-spark-1.3-contributor": (0.10, 0.002, 0.20),
    "muse-spark-1.2-contributor": (0.10, 0.002, 0.20),
    "muse-spark-1.3": (1.25, 0.15, 4.25),
    "muse-spark-1.2": (1.25, 0.15, 4.25),
    "muse-spark-1.1": (1.25, 0.15, 4.25),
    "muse-ember-1.0": (0.10, 0.004, 0.50),
    "muse-wonder-1.0": (4.00, 0.20, 20.00),
}


@dataclass
class Usage:
    calls: int = 0
    prompt_tokens: int = 0
    cached_tokens: int = 0
    completion_tokens: int = 0
    reasoning_tokens: int = 0
    seconds: float = 0.0

    def add(self, other: "Usage") -> None:
        for name in self.__dataclass_fields__:
            setattr(self, name, getattr(self, name) + getattr(other, name))

    def cost_usd(self, model: str) -> float | None:
        if model not in PRICES:
            return None
        p_in, p_cached, p_out = PRICES[model]
        fresh = self.prompt_tokens - self.cached_tokens
        return (fresh * p_in + self.cached_tokens * p_cached + self.completion_tokens * p_out) / 1e6


class RateLimiter:
    """Spaces request starts so that at most `per_minute` begin in any minute."""

    def __init__(self, per_minute: int):
        self.interval = 60.0 / max(per_minute, 1)
        self.lock = threading.Lock()
        self.next_time = 0.0

    def wait(self) -> None:
        with self.lock:
            now = time.monotonic()
            start = max(now, self.next_time)
            self.next_time = start + self.interval
        if start > now:
            time.sleep(start - now)


@dataclass
class LLM:
    api_key: str
    base_url: str
    model: str
    reasoning_effort: str | None = "medium"
    max_completion_tokens: int = 16000
    seed: int | None = None
    per_minute: int = 120
    max_retries: int = 14  # with 60 s back-off this waits out about ten minutes of rate limiting
    request_timeout_s: float = 600
    client: OpenAI = field(init=False)
    limiter: RateLimiter = field(init=False)

    def __post_init__(self) -> None:
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url, timeout=self.request_timeout_s, max_retries=0)
        self.limiter = RateLimiter(self.per_minute)

    def chat(self, messages: list[dict], tools: list[dict] | None = None, usage: Usage | None = None):
        """One chat completion. Returns the assistant message object; adds token counts to `usage`."""
        kwargs: dict = {
            "model": self.model,
            "messages": messages,
            "max_completion_tokens": self.max_completion_tokens,
            "stream": False,  # some gateways stream unless told not to
        }
        if self.reasoning_effort:
            kwargs["reasoning_effort"] = self.reasoning_effort
        if self.seed is not None:
            kwargs["seed"] = self.seed
        if tools:
            kwargs["tools"] = tools
        delay = 2.0
        for attempt in range(self.max_retries + 1):
            self.limiter.wait()
            start = time.monotonic()
            try:
                response = self.client.chat.completions.create(**kwargs)
            except (RateLimitError, APIConnectionError, APITimeoutError) as e:
                error = e
            except APIStatusError as e:
                if e.status_code < 500:
                    raise
                error = e
            else:
                if usage is not None:
                    u = response.usage
                    details = getattr(u, "completion_tokens_details", None)
                    cached = getattr(getattr(u, "prompt_tokens_details", None), "cached_tokens", 0) or 0
                    usage.add(Usage(1, u.prompt_tokens, cached, u.completion_tokens,
                                    getattr(details, "reasoning_tokens", 0) or 0, time.monotonic() - start))
                return response.choices[0]
            if attempt == self.max_retries:
                raise error
            time.sleep(delay)
            delay = min(delay * 2, 60.0)
        raise RuntimeError("unreachable")
