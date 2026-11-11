"""Strict execution accuracy (EX), as in the official BIRD Mini-Dev evaluation script.

A prediction is correct when the set of rows it returns equals the set of rows the gold SQL returns
(`set(predicted_res) == set(ground_truth_res)` in bird-bench/mini_dev evaluation/evaluation_ex.py).
Execution errors and time-outs count as wrong.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .db import execute

GOLD_TIMEOUT_S = 300.0


@dataclass
class Verdict:
    ex: int
    outcome: str  # correct | wrong_result | empty_result | exec_error | timeout | blocked | no_sql
    detail: str = ""
    pred_rows: int | None = None
    gold_rows: int | None = None


def gold_rows(db_path: Path, gold_sql: str) -> set:
    result = execute(db_path, gold_sql, GOLD_TIMEOUT_S)
    if not result.ok:
        raise RuntimeError(f"Gold SQL failed on {db_path.name}: {result.error}")
    return set(result.rows)


def judge(db_path: Path, predicted_sql: str | None, gold: set, timeout_s: float) -> Verdict:
    if not predicted_sql:
        return Verdict(0, "no_sql", gold_rows=len(gold))
    result = execute(db_path, predicted_sql, timeout_s)
    if not result.ok:
        outcome = {"timeout": "timeout", "blocked": "blocked"}.get(result.error_type, "exec_error")
        return Verdict(0, outcome, (result.error or "")[:300], gold_rows=len(gold))
    try:
        predicted = set(result.rows)
    except TypeError as e:  # unhashable cell, cannot happen with sqlite3 value types
        return Verdict(0, "exec_error", str(e), gold_rows=len(gold))
    if predicted == gold:
        return Verdict(1, "correct", pred_rows=len(predicted), gold_rows=len(gold))
    outcome = "empty_result" if not predicted else "wrong_result"
    return Verdict(0, outcome, pred_rows=len(predicted), gold_rows=len(gold))
