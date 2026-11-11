"""BIRD Mini-Dev (2026-10 release, SQLite): questions, official fixed prompts and database paths.

Sources (CC BY-SA 4.0):
  questions + prompts: https://huggingface.co/datasets/birdsql/bird_mini_dev
  databases:           "BIRD Dev Complete Package" linked from the dataset card
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

QUESTIONS_FILE = "mini_dev_sqlite_2026.jsonl"
PROMPTS_FILE = "baseline_prompts_sqlite_2026.jsonl"
DB_SUBDIR = Path("minidev") / "MINIDEV" / "dev_databases"


@dataclass(frozen=True)
class Example:
    question_id: int
    db_id: str
    question: str
    evidence: str
    gold_sql: str
    difficulty: str
    prompt: str  # official fixed prompt, byte-for-byte from baseline_inference/
    db_path: Path


def _read_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_examples(root: Path, limit: int | None = None, question_ids: list[int] | None = None) -> list[Example]:
    questions = {r["question_id"]: r for r in _read_jsonl(root / QUESTIONS_FILE)}
    prompts = {r["question_id"]: r for r in _read_jsonl(root / PROMPTS_FILE)}
    if set(questions) != set(prompts):
        raise RuntimeError("Question file and prompt file cover different question ids")
    examples = []
    for qid in sorted(questions):
        q, p = questions[qid], prompts[qid]
        if q["SQL"] != p["SQL"] or q["question"] != p["question"]:
            raise RuntimeError(f"Question {qid}: annotations differ between data/ and baseline_inference/")
        db_path = root / DB_SUBDIR / q["db_id"] / f"{q['db_id']}.sqlite"
        if not db_path.exists():
            raise FileNotFoundError(db_path)
        examples.append(
            Example(
                question_id=qid,
                db_id=q["db_id"],
                question=q["question"],
                evidence=q.get("evidence") or "",
                gold_sql=q["SQL"],
                difficulty=q["difficulty"],
                prompt=p["prompt"],
                db_path=db_path,
            )
        )
    if question_ids:
        wanted = set(question_ids)
        examples = [e for e in examples if e.question_id in wanted]
    if limit:
        examples = examples[:limit]
    return examples
