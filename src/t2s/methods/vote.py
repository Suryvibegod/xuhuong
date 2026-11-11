"""Method `vote`: solve the question several times and keep the answer most attempts agree on.

Self-consistency by execution: each attempt's final SQL is run, attempts are grouped by the result they
return, and the largest group wins (the earliest attempt on a tie). Nothing about the gold answer is used.
"""
from __future__ import annotations

from ..config import RunConfig
from ..data import Example
from ..db import execute
from ..llm import LLM
from .common import MethodResult


def _signature(rows: list[tuple]) -> frozenset:
    """Result as a set of rows, with floats rounded to 9 significant digits so arithmetic noise does not split groups."""
    def norm(v):
        return float(f"{v:.9g}") if isinstance(v, float) else v

    return frozenset(tuple(norm(v) for v in row) for row in rows)


def run_vote(example: Example, llm: LLM, cfg: RunConfig) -> MethodResult:
    from . import METHODS  # late import: METHODS includes this function

    base = METHODS[cfg.vote.get("base", "agent")]
    k = int(cfg.vote.get("k", 3))
    result = MethodResult(sql=None, rounds=0)
    groups: dict[frozenset, list[int]] = {}
    attempts: list[MethodResult] = []
    for i in range(k):
        attempt = base(example, llm, cfg)
        attempts.append(attempt)
        result.usage.add(attempt.usage)
        result.sql_executions += attempt.sql_executions
        result.rounds += attempt.rounds
        signature = None
        if attempt.sql:
            outcome = execute(example.db_path, attempt.sql, cfg.sql_timeout_s)
            result.sql_executions += 1
            if outcome.ok:
                signature = _signature(outcome.rows)
                groups.setdefault(signature, []).append(i)
        result.trace.append({"step": i + 1, "type": "attempt", "sql": attempt.sql, "stop_reason": attempt.stop_reason,
                             "rows": len(signature) if signature is not None else None})
    if groups:
        winners = max(groups.values(), key=lambda members: (len(members), -members[0]))
        chosen = winners[0]
        result.sql = attempts[chosen].sql
        result.stop_reason = f"vote_{len(winners)}_of_{k}"
        result.trace.append({"step": k + 1, "type": "vote", "chosen_attempt": chosen + 1,
                             "group_sizes": sorted((len(m) for m in groups.values()), reverse=True)})
    else:
        fallback = next((a for a in attempts if a.sql), None)
        result.sql = fallback.sql if fallback else None
        result.stop_reason = "vote_no_valid_result"
    return result
