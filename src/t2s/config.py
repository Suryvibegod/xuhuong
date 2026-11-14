"""Configuration: YAML run config plus machine-local settings from .env files."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from dotenv import load_dotenv

USER_ENV = Path.home() / ".config" / "co5179-text2sql" / ".env"


def load_env() -> None:
    """Load secrets and local paths. Real environment variables win over files."""
    load_dotenv(USER_ENV, override=False)
    load_dotenv(Path.cwd() / ".env", override=False)


@dataclass
class RunConfig:
    method: str = "agent"
    model: str = "muse-ember-1.0"
    reasoning_effort: str | None = "low"
    max_completion_tokens: int = 16000
    seed: int | None = 7
    api_key_env: str = "META_API_KEY"      # environment variable that holds the API key
    base_url_env: str = "META_BASE_URL"    # environment variable that holds the OpenAI-compatible base URL
    split: str = "minidev"                 # minidev (500 BIRD Mini-Dev questions) | heldout (heldout/bird_dev_heldout.jsonl)
    limit: int | None = None
    question_ids: list[int] | None = None
    workers: int = 8
    max_requests_per_minute: int = 120
    sql_timeout_s: float = 30.0
    refine: dict = field(default_factory=lambda: {"max_rounds": 3})
    agent: dict = field(default_factory=lambda: {"max_steps": 12, "rows_shown": 20, "explore_timeout_s": 15, "checklist": True})
    vote: dict = field(default_factory=lambda: {"base": "agent", "k": 3})

    @classmethod
    def from_yaml(cls, path: str | Path) -> "RunConfig":
        raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        known = {k: v for k, v in raw.items() if k in cls.__dataclass_fields__}
        unknown = sorted(set(raw) - set(known))
        if unknown:
            raise ValueError(f"Unknown config keys: {unknown}")
        return cls(**known)


def data_dir() -> Path:
    """Where the benchmark lives. Defaults to a cache folder that the runner fills on first use."""
    value = os.environ.get("T2S_DATA_DIR")
    return Path(value) if value else Path.home() / ".cache" / "co5179-text2sql" / "bird"


def out_dir() -> Path:
    return Path(os.environ.get("T2S_OUT_DIR") or (Path.cwd() / "results"))


def api_settings(cfg: RunConfig | None = None) -> tuple[str, str]:
    key_env = cfg.api_key_env if cfg else "META_API_KEY"
    url_env = cfg.base_url_env if cfg else "META_BASE_URL"
    key = os.environ.get(key_env)
    if not key:
        raise RuntimeError(f"{key_env} is not set. Set it in the environment or in ~/.config/co5179-text2sql/.env")
    return key, os.environ.get(url_env, "https://api.meta.ai/v1")
