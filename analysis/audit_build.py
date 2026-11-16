"""Build a blind gold-label audit: does each gold SQL answer its question?

    python analysis/audit_build.py <log dir> <out dir> [run ids for discordant questions ...]

Cases mix three groups, shuffled, with opaque ids so the reader cannot tell which benchmark a case is from:
  - 100 random Mini-Dev questions,
  - 100 random held-out questions (BIRD dev, not in Mini-Dev),
  - every held-out question on which two given runs disagree (correct in one, wrong in the other).
Each case carries the question, evidence, gold SQL, the database file and a preview of the gold result.
The key that maps case ids back to benchmark and question id is written to a separate file.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from t2s.config import data_dir  # noqa: E402
from t2s.data import load_examples, load_heldout  # noqa: E402
from t2s.db import execute  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired import read_log  # noqa: E402


def preview(db_path: Path, sql: str) -> dict:
    result = execute(db_path, sql, 120, max_rows=5)
    if not result.ok:
        return {"error": (result.error or "")[:200]}
    count = execute(db_path, f"SELECT COUNT(*) FROM ({sql})", 120)
    rows = count.rows[0][0] if count.ok and count.rows else None
    return {"columns": list(result.columns), "first_rows": [list(r) for r in result.rows[:5]], "row_count": rows}


def main() -> None:
    log_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(2026)
    mini = load_examples(data_dir())
    held = load_heldout(data_dir())
    picked = [("minidev", e) for e in rng.sample(mini, 100)] + [("heldout", e) for e in rng.sample(held, 100)]
    held_by_id = {e.question_id: e for e in held}
    logs = [read_log(log_dir / f"{rid}.log") for rid in sys.argv[3:]]
    discordant = set()
    for i in range(len(logs)):
        for j in range(i + 1, len(logs)):
            shared = set(logs[i]) & set(logs[j])
            discordant |= {q for q in shared if logs[i][q] != logs[j][q]}
    chosen = {e.question_id for s, e in picked if s == "heldout"}
    picked += [("heldout", held_by_id[q]) for q in sorted(discordant - chosen) if q in held_by_id]
    rng.shuffle(picked)
    cases, key = [], []
    for n, (source, e) in enumerate(picked, 1):
        case_id = f"C{n:03d}"
        cases.append({"case": case_id, "db_id": e.db_id, "db_path": str(e.db_path), "question": e.question,
                      "evidence": e.evidence, "gold_sql": e.gold_sql, "gold_result": preview(e.db_path, e.gold_sql)})
        key.append({"case": case_id, "benchmark": source, "question_id": e.question_id,
                    "group": "random" if (source == "minidev" or e.question_id in chosen) else "discordant"})
    (out / "cases.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False, default=str) + "\n" for c in cases), encoding="utf-8")
    (out / "key.jsonl").write_text("".join(json.dumps(k) + "\n" for k in key), encoding="utf-8")
    print(f"{len(cases)} cases: 100 Mini-Dev, 100 held-out random, {len(cases) - 200} held-out discordant")


if __name__ == "__main__":
    main()
