"""Method `refine`: fixed prompt, then execute the answer and let the model repair it.

The loop follows the Refiner agent of MAC-SQL (Wang et al., COLING 2025, github.com/wbbeyourself/MAC-SQL):
a query is sent back for repair when it fails to execute or returns nothing. The model never sees the gold
SQL or the gold result; it only sees what its own query did on the database.
"""
from __future__ import annotations

from ..config import RunConfig
from ..data import Example
from ..db import execute, render_rows
from ..llm import LLM
from .common import MethodResult, extract_sql

REPAIR = """I ran your SQL on the SQLite database.

Your SQL:
```sql
{sql}
```

Outcome: {outcome}

Work out what went wrong (wrong table or column, wrong literal value or format, wrong join, a filter that is too strict), \
then give a corrected query that answers the original question. Keep to the output rules of the task: return only what \
the question asks for. Enclose the final query in a ```sql code block."""


def run_refine(example: Example, llm: LLM, cfg: RunConfig) -> MethodResult:
    result = MethodResult(sql=None)
    max_rounds = int(cfg.refine.get("max_rounds", 3))
    messages: list[dict] = [{"role": "user", "content": example.prompt}]
    for round_no in range(1, max_rounds + 2):
        choice = llm.chat(messages, usage=result.usage)
        result.rounds = round_no
        sql = extract_sql(choice.message.content)
        if sql is None:
            result.trace.append({"step": round_no, "type": "answer", "sql": None})
            result.stop_reason = "no_sql" if result.sql is None else "answer"
            return result
        result.sql = sql
        outcome = execute(example.db_path, sql, cfg.sql_timeout_s, max_rows=5)
        result.sql_executions += 1
        if outcome.ok and outcome.rows:
            result.trace.append({"step": round_no, "type": "answer", "sql": sql, "exec": "ok",
                                 "preview": render_rows(outcome.columns, outcome.rows, 5)})
            result.stop_reason = "answer"
            return result
        problem = "The query ran but returned no rows." if outcome.ok else f"Execution failed: {outcome.error}"
        result.trace.append({"step": round_no, "type": "answer", "sql": sql, "exec": problem})
        if round_no > max_rounds:
            result.stop_reason = "max_rounds"
            return result
        messages.append({"role": "assistant", "content": choice.message.content or ""})
        messages.append({"role": "user", "content": REPAIR.format(sql=sql, outcome=problem)})
    return result
