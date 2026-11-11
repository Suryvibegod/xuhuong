from __future__ import annotations

import re
from dataclasses import dataclass, field

from ..llm import Usage

_FENCE = re.compile(r"```(?:sql|sqlite)?\s*\n?(.*?)```", re.S | re.I)
_BARE = re.compile(r"\b(with|select)\b.*", re.S | re.I)


@dataclass
class MethodResult:
    sql: str | None                    # final answer, None when the model produced nothing usable
    usage: Usage = field(default_factory=Usage)
    sql_executions: int = 0            # queries the method itself ran against the database
    rounds: int = 1                    # model turns
    stop_reason: str = "answer"        # answer | submitted | max_rounds | max_steps | no_sql
    trace: list[dict] = field(default_factory=list)  # compact step log for the demo and error analysis


def extract_sql(text: str | None) -> str | None:
    """Last ```sql fenced block; otherwise text from the first SELECT/WITH."""
    if not text:
        return None
    blocks = [b.strip() for b in _FENCE.findall(text) if b.strip()]
    if blocks:
        return blocks[-1].rstrip(";").strip() or None
    m = _BARE.search(text)
    return m.group(0).strip().rstrip(";").strip() if m else None
