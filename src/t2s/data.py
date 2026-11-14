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


HELDOUT_FILE = Path(__file__).resolve().parents[2] / "heldout" / "bird_dev_heldout.jsonl"


def prompt_templates(root: Path) -> dict[tuple[str, bool], str]:
    """One official prompt template per (database, has evidence), taken from the Mini-Dev baseline prompts.

    Every Mini-Dev prompt on the same database is identical apart from the question and evidence text,
    so a held-out question gets exactly the prompt format the benchmark authors use.
    """
    questions = {r["question_id"]: r for r in _read_jsonl(root / QUESTIONS_FILE)}
    templates: dict[tuple[str, bool], set[str]] = {}
    for p in _read_jsonl(root / PROMPTS_FILE):
        q = questions[p["question_id"]]
        evidence = q.get("evidence") or ""
        text = p["prompt"]
        if text.count(q["question"]) != 1 or (evidence and text.count(evidence) != 1):
            continue
        text = text.replace(q["question"], "<<QUESTION>>", 1)
        if evidence:
            text = text.replace(evidence, "<<EVIDENCE>>", 1)
        templates.setdefault((q["db_id"], bool(evidence)), set()).add(text)
    ambiguous = [k for k, v in templates.items() if len(v) != 1]
    if ambiguous:
        raise RuntimeError(f"Prompt template is not unique for {ambiguous}")
    return {k: next(iter(v)) for k, v in templates.items()}


def load_heldout(root: Path, path: Path = HELDOUT_FILE, limit: int | None = None,
                 question_ids: list[int] | None = None) -> list[Example]:
    """BIRD dev questions not in Mini-Dev (see heldout/build_heldout.py), on the Mini-Dev SQLite databases."""
    templates = prompt_templates(root)
    examples = []
    for q in _read_jsonl(path):
        evidence = q.get("evidence") or ""
        prompt = templates[(q["db_id"], bool(evidence))].replace("<<QUESTION>>", q["question"], 1)
        if evidence:
            prompt = prompt.replace("<<EVIDENCE>>", evidence, 1)
        db_path = root / DB_SUBDIR / q["db_id"] / f"{q['db_id']}.sqlite"
        if not db_path.exists():
            raise FileNotFoundError(db_path)
        examples.append(Example(q["question_id"], q["db_id"], q["question"], evidence, q["SQL"],
                                q["difficulty"], prompt, db_path))
    if question_ids:
        wanted = set(question_ids)
        examples = [e for e in examples if e.question_id in wanted]
    if limit:
        examples = examples[:limit]
    return examples
