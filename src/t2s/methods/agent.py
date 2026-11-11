"""Method `agent`: the model explores the database with read-only SQL before committing to an answer.

The tool set is a reduced form of the Spider-Agent action space (Lei et al., ICLR 2025,
github.com/xlang-ai/Spider2): ExecuteSQL and Terminate. Schema, question and evidence come from the same
official fixed prompt as the other methods, so the only difference is the ability to act on the database.
"""
from __future__ import annotations

import json

from ..config import RunConfig
from ..data import Example
from ..db import execute, render_rows
from ..llm import LLM
from .common import MethodResult, extract_sql

AGENT_NOTE = """

You are connected to this database through tools. The instructions above about thinking and the output format
are replaced by the following:
- Use `run_sql` to check anything you are unsure of before answering: how values are actually written
  (spelling, case, date and number formats, NULLs), which join keys match, and whether a draft query returns
  sensible rows. Queries are read-only and limited in time; only the first rows are shown.
- When you are confident, call `submit_sql` once with the final query. It must return exactly what the
  question asks for: no extra columns, no missing columns.
- Do not ask the user anything. You have a limited number of turns, so explore only what matters."""

TOOLS = [
    {"type": "function", "function": {
        "name": "run_sql",
        "description": "Run one read-only SQLite SELECT statement on the database and see the first rows or the error.",
        "parameters": {"type": "object", "properties": {"sql": {"type": "string", "description": "A single SELECT statement."}},
                       "required": ["sql"]}}},
    {"type": "function", "function": {
        "name": "submit_sql",
        "description": "Submit the final SQLite query that answers the question. Ends the task.",
        "parameters": {"type": "object", "properties": {"sql": {"type": "string", "description": "The final SELECT statement."}},
                       "required": ["sql"]}}},
]


def _args(raw: str) -> dict:
    try:
        value = json.loads(raw or "{}")
        return value if isinstance(value, dict) else {}
    except json.JSONDecodeError:
        return {}


def run_agent(example: Example, llm: LLM, cfg: RunConfig) -> MethodResult:
    result = MethodResult(sql=None)
    max_steps = int(cfg.agent.get("max_steps", 12))
    rows_shown = int(cfg.agent.get("rows_shown", 20))
    explore_timeout = float(cfg.agent.get("explore_timeout_s", 15))
    messages: list[dict] = [{"role": "user", "content": example.prompt + AGENT_NOTE}]
    last_good_sql: str | None = None

    for step in range(1, max_steps + 1):
        if step == max_steps:
            messages.append({"role": "user", "content": "This is your last turn. Call submit_sql now with your best query."})
        choice = llm.chat(messages, tools=TOOLS, usage=result.usage)
        result.rounds = step
        msg = choice.message
        calls = msg.tool_calls or []
        if not calls:
            sql = extract_sql(msg.content)
            result.trace.append({"step": step, "type": "text_answer", "sql": sql})
            if sql:
                result.sql, result.stop_reason = sql, "answer"
                return result
            messages.append({"role": "assistant", "content": msg.content or ""})
            messages.append({"role": "user", "content": "Use run_sql to explore or submit_sql to answer."})
            continue

        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [{"id": c.id, "type": "function",
                            "function": {"name": c.function.name, "arguments": c.function.arguments}} for c in calls],
        })
        submitted: str | None = None
        for call in calls:
            sql = (_args(call.function.arguments).get("sql") or "").strip().rstrip(";").strip()
            if call.function.name == "submit_sql":
                submitted = sql or submitted
                reply = "Submitted."
                result.trace.append({"step": step, "type": "submit", "sql": sql})
            elif call.function.name == "run_sql":
                outcome = execute(example.db_path, sql, explore_timeout, max_rows=rows_shown)
                result.sql_executions += 1
                if outcome.ok:
                    last_good_sql = sql
                    reply = render_rows(outcome.columns, outcome.rows, rows_shown) if outcome.rows else "(no rows)"
                else:
                    reply = f"ERROR: {outcome.error}"
                result.trace.append({"step": step, "type": "run_sql", "sql": sql, "result": reply[:1500]})
            else:
                reply = f"Unknown tool {call.function.name}."
            messages.append({"role": "tool", "tool_call_id": call.id, "content": reply[:6000]})
        if submitted:
            result.sql, result.stop_reason = submitted, "submitted"
            return result

    # Out of turns without a submission: fall back to the last query that ran.
    result.sql, result.stop_reason = last_good_sql, "max_steps"
    return result
