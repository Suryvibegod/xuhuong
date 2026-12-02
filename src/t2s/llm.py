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
    # Anthropic list prices read 2026-12-01 (Claude API skill model table); thinking tokens are billed as output.
    "claude-sonnet-5-5": (2.00, 0.10, 10.00),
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


# ---------------------------------------------------------------------------------------------------------
# Claude models through the official Anthropic SDK, behind the same chat() interface the methods use.
# ---------------------------------------------------------------------------------------------------------
import json as _json
from types import SimpleNamespace as _NS


@dataclass
class AnthropicLLM:
    """Same chat() contract as LLM, for Claude models (messages API, adaptive thinking, effort).

    The methods speak the OpenAI chat format. This class converts their messages and tools to the Messages
    API and converts the reply back (message.content, message.tool_calls, finish_reason). Claude's thinking
    blocks must go back unchanged on later turns of the same conversation, so each assistant turn's raw
    content is kept per thread and replayed when the method sends that turn again.
    """
    api_key: str
    model: str
    reasoning_effort: str | None = "medium"
    max_completion_tokens: int = 16000
    per_minute: int = 120
    max_retries: int = 14
    request_timeout_s: float = 600
    client: object = field(init=False)
    limiter: RateLimiter = field(init=False)
    _local: threading.local = field(init=False)

    def __post_init__(self) -> None:
        import anthropic

        self._anthropic = anthropic
        self.client = anthropic.Anthropic(api_key=self.api_key, timeout=self.request_timeout_s, max_retries=0)
        self.limiter = RateLimiter(self.per_minute)
        self._local = threading.local()

    # -- conversion ----------------------------------------------------------------------------------------
    def _raw_turns(self) -> dict:
        if not hasattr(self._local, "turns"):
            self._local.turns = {}
        return self._local.turns

    def _convert(self, messages: list[dict]) -> list[dict]:
        if len(messages) == 1:  # a new conversation on this thread
            self._raw_turns().clear()
        raw = self._raw_turns()
        out: list[dict] = []
        pending_results: list[dict] = []

        def flush() -> None:
            if pending_results:
                out.append({"role": "user", "content": list(pending_results)})
                pending_results.clear()

        for m in messages:
            role = m["role"]
            if role == "tool":
                pending_results.append({"type": "tool_result", "tool_use_id": m["tool_call_id"], "content": m["content"]})
                continue
            flush()
            if role == "assistant":
                calls = m.get("tool_calls") or []
                key = ("tool", calls[0]["id"]) if calls else ("text", m.get("content") or "")
                if key in raw:
                    out.append({"role": "assistant", "content": raw[key]})
                elif calls:
                    blocks = [{"type": "text", "text": m["content"]}] if m.get("content") else []
                    blocks += [{"type": "tool_use", "id": c["id"], "name": c["function"]["name"],
                                "input": _json.loads(c["function"]["arguments"] or "{}")} for c in calls]
                    out.append({"role": "assistant", "content": blocks})
                else:
                    out.append({"role": "assistant", "content": m.get("content") or ""})
            else:
                out.append({"role": "user", "content": m["content"]})
        flush()
        return out

    @staticmethod
    def _tools(tools: list[dict] | None) -> list[dict] | None:
        if not tools:
            return None
        return [{"name": t["function"]["name"], "description": t["function"].get("description", ""),
                 "input_schema": t["function"]["parameters"]} for t in tools]

    def _choice(self, response):
        text = "".join(b.text for b in response.content if b.type == "text")
        calls = [_NS(id=b.id, type="function", function=_NS(name=b.name, arguments=_json.dumps(b.input)))
                 for b in response.content if b.type == "tool_use"]
        raw = self._raw_turns()
        if calls:
            raw[("tool", calls[0].id)] = response.content
        else:
            raw[("text", text)] = response.content
        finish = {"end_turn": "stop", "tool_use": "tool_calls", "max_tokens": "length"}.get(response.stop_reason,
                                                                                            response.stop_reason)
        return _NS(message=_NS(content=text, tool_calls=calls or None), finish_reason=finish)

    # -- call ----------------------------------------------------------------------------------------------
    def chat(self, messages: list[dict], tools: list[dict] | None = None, usage: Usage | None = None):
        a = self._anthropic
        kwargs: dict = {"model": self.model, "max_tokens": self.max_completion_tokens, "messages": self._convert(messages)}
        if self.reasoning_effort:
            kwargs["output_config"] = {"effort": self.reasoning_effort}
        converted_tools = self._tools(tools)
        if converted_tools:
            kwargs["tools"] = converted_tools
        delay = 2.0
        for attempt in range(self.max_retries + 1):
            self.limiter.wait()
            start = time.monotonic()
            try:
                if self.max_completion_tokens > 16000:
                    with self.client.messages.stream(**kwargs) as stream:
                        response = stream.get_final_message()
                else:
                    response = self.client.messages.create(**kwargs)
            except (a.RateLimitError, a.APIConnectionError, a.APITimeoutError) as e:
                error = e
            except a.APIStatusError as e:
                if e.status_code < 500 and e.status_code not in (408, 409, 529):
                    raise
                error = e
            else:
                if usage is not None:
                    u = response.usage
                    cache_read = getattr(u, "cache_read_input_tokens", 0) or 0
                    cache_write = getattr(u, "cache_creation_input_tokens", 0) or 0
                    details = getattr(u, "output_tokens_details", None)
                    usage.add(Usage(1, u.input_tokens + cache_read + cache_write, cache_read, u.output_tokens,
                                    getattr(details, "thinking_tokens", 0) or 0, time.monotonic() - start))
                return self._choice(response)
            if attempt == self.max_retries:
                raise error
            time.sleep(delay)
            delay = min(delay * 2, 60.0)
        raise RuntimeError("unreachable")


def make_llm(api_key: str, base_url: str, model: str, reasoning_effort: str | None, max_completion_tokens: int,
             seed: int | None, per_minute: int = 120, **kwargs):
    """Claude models go through the Anthropic SDK; every other model through the OpenAI-compatible client."""
    if model.startswith("claude-"):
        return AnthropicLLM(api_key, model, reasoning_effort, max_completion_tokens, per_minute, **kwargs)
    return LLM(api_key, base_url, model, reasoning_effort, max_completion_tokens, seed, per_minute, **kwargs)
