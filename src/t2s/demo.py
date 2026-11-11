"""Use the same three methods on any SQLite database: schema rendering and prompt building for the demo.

The prompt wording is the BIRD Mini-Dev fixed template (baseline_inference/prompt_template.txt in
birdsql/bird_mini_dev), so the demo asks the model in exactly the way the benchmark does.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from .data import Example

TEMPLATE = """Task Overview:
You are a data science expert. Below, you are provided with a database schema and a natural language question. Your task is to understand the schema and generate a valid SQL query to answer the question.

Database Engine:
SQLite

Database Schema:
{schema}This schema describes the database's structure, including tables, columns, primary keys, foreign keys, and any relevant relationships or constraints.

Question:
{question_block}

Instructions:
- Make sure you only output the information that is asked in the question. If the question asks for a specific column, make sure to only include that column in the SELECT clause, nothing more.
- The generated query should return all of the information asked in the question without any missing or extra information.
- Before generating the final SQL query, please think through the steps of how to write the query.

Output Format:
In your answer, please enclose the generated SQL query in a code block:
```sql
-- Your SQL query
```

Take a deep breath and think step by step to find the correct SQL query."""


def render_schema(db_path: Path, descriptions: dict[str, dict[str, str]] | None = None, examples_per_column: int = 2) -> str:
    """CREATE TABLE text with a note and example values per column, in the style of the BIRD prompts."""
    descriptions = descriptions or {}
    con = sqlite3.connect(f"file:{Path(db_path).as_posix()}?mode=ro", uri=True)
    try:
        tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY rowid")]
        parts = []
        for table in tables:
            columns = con.execute(f"PRAGMA table_info(`{table}`)").fetchall()
            lines = []
            for _, name, ctype, _, _, _ in columns:
                values = [r[0] for r in con.execute(
                    f"SELECT DISTINCT `{name}` FROM `{table}` WHERE `{name}` IS NOT NULL LIMIT {examples_per_column}")]
                note = descriptions.get(table, {}).get(name, name)
                lines.append(f"    `{name}` {ctype or 'TEXT'}, -- {note}; example: {values!r}")
            keys = [name for _, name, _, _, _, pk in sorted(columns, key=lambda c: c[5]) if pk]
            if keys:
                lines.append("    PRIMARY KEY (" + ", ".join(f"`{k}`" for k in keys) + "),")
            for fk in con.execute(f"PRAGMA foreign_key_list(`{table}`)"):
                lines.append(f"    FOREIGN KEY (`{fk[3]}`) REFERENCES `{fk[2]}` (`{fk[4]}`),")
            lines[-1] = lines[-1].rstrip(",") if lines[-1].lstrip().startswith(("PRIMARY", "FOREIGN")) else lines[-1]
            parts.append(f"CREATE TABLE `{table}` (\n" + "\n".join(lines) + "\n);")
        return "\n\n".join(parts) + "\n\n"
    finally:
        con.close()


def build_prompt(schema: str, question: str, evidence: str = "") -> str:
    block = f"{evidence.strip()}\n{question.strip()}" if evidence.strip() else question.strip()
    return TEMPLATE.format(schema=schema, question_block=block)


def make_example(db_path: Path, schema: str, question: str, evidence: str = "", gold_sql: str = "",
                 question_id: int = 0, difficulty: str = "") -> Example:
    return Example(question_id=question_id, db_id=Path(db_path).stem, question=question, evidence=evidence,
                   gold_sql=gold_sql or "", difficulty=difficulty, prompt=build_prompt(schema, question, evidence),
                   db_path=Path(db_path))


def load_questions(path: Path) -> list[dict]:
    with Path(path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]
