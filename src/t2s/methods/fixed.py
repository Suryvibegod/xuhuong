"""Method `fixed`: the official BIRD Mini-Dev fixed prompt, one model call, no database access."""
from __future__ import annotations

from ..config import RunConfig
from ..data import Example
from ..llm import LLM
from .common import MethodResult, extract_sql


def run_fixed(example: Example, llm: LLM, cfg: RunConfig) -> MethodResult:
    result = MethodResult(sql=None)
    choice = llm.chat([{"role": "user", "content": example.prompt}], usage=result.usage)
    result.sql = extract_sql(choice.message.content)
    result.stop_reason = "answer" if result.sql else "no_sql"
    result.trace.append({"step": 1, "type": "answer", "sql": result.sql, "finish_reason": choice.finish_reason})
    return result
