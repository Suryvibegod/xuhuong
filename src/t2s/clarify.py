"""Ask the user before writing SQL when a business question has more than one reasonable reading.

Used by the demo only; the benchmark runs never ask (BIRD questions come with their evidence and have no
user to answer). One model call returns either {"ambiguous": false} or a short question with options;
the chosen option is added to the business note that every method receives.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from .llm import LLM, Usage

PROMPT = """You check whether a business question about a database can be answered without guessing what the user means.

Database schema:
{schema}
Question: {question}
Business note from the user: {evidence}

Ambiguous means a reasonable analyst could write two queries that return different answers, for example:
revenue gross or net of returns, which date column defines the period, count orders or customers,
"best" by revenue, by units or by order count. Missing details that the schema or the note already settle
are not ambiguous. Do not ask about formatting, sorting or how many decimals.

If one reading is clearly intended, reply exactly: {{"ambiguous": false}}
Otherwise reply with one JSON object:
{{"ambiguous": true, "question": "<one short clarifying question in Vietnamese>",
 "options": ["<2 to 4 short Vietnamese options, each a concrete definition the SQL can follow>"]}}
Reply with JSON only."""

_OBJECT = re.compile(r"\{.*\}", re.S)


@dataclass
class Clarification:
    ambiguous: bool
    question: str = ""
    options: list[str] = field(default_factory=list)
    usage: Usage = field(default_factory=Usage)
    raw: str = ""


def parse(text: str | None) -> tuple[bool, str, list[str]]:
    """Lenient JSON parse; anything unusable counts as not ambiguous so the demo simply proceeds."""
    match = _OBJECT.search(text or "")
    if not match:
        return False, "", []
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return False, "", []
    options = [str(o).strip() for o in data.get("options") or [] if str(o).strip()][:4]
    question = str(data.get("question") or "").strip()
    if not data.get("ambiguous") or not question or len(options) < 2:
        return False, "", []
    return True, question, options


def clarify(llm: LLM, schema: str, question: str, evidence: str = "") -> Clarification:
    usage = Usage()
    message = llm.chat([{"role": "user", "content": PROMPT.format(schema=schema, question=question.strip(),
                                                                   evidence=evidence.strip() or "(none)")}],
                       usage=usage)
    raw = message.message.content or ""
    ambiguous, ask, options = parse(raw)
    return Clarification(ambiguous, ask, options, usage, raw)


def with_answer(evidence: str, answer: str) -> str:
    """Business note after the user's choice; the methods see it like any other evidence."""
    note = f"Người dùng làm rõ: {answer.strip()}"
    return f"{evidence.strip()}\n{note}" if evidence.strip() else note
