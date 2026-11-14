"""Build the held-out question set: BIRD dev questions that are not in BIRD Mini-Dev (2026-10).

The pre-submit checklist was written after reading agent errors on the 500 Mini-Dev questions, so its
gain on Mini-Dev may be optimistic. These questions were never read while writing it.

Inputs (CC BY-SA 4.0):
  dev.json            from dev_20240627/ in https://bird-bench.oss-cn-beijing.aliyuncs.com/dev.zip
  mini_dev_sqlite.jsonl  from https://huggingface.co/datasets/birdsql/bird_mini_dev (data/)

Kept: moderate and challenging dev questions whose question text and gold SQL both differ from every
Mini-Dev question on the same database. Simple questions are left out: there is little room for a
checklist to help on them and they would dilute the comparison.

    python heldout/build_heldout.py <dev.json> <mini_dev_sqlite.jsonl>
"""
import hashlib
import json
import sys
from pathlib import Path

dev_path, mini_path = Path(sys.argv[1]), Path(sys.argv[2])
dev = json.loads(dev_path.read_text(encoding="utf-8"))
mini = [json.loads(line) for line in mini_path.read_text(encoding="utf-8").splitlines() if line.strip()]


def norm(text: str) -> str:
    return " ".join(text.lower().split())


seen_q = {(m["db_id"], norm(m["question"])) for m in mini}
seen_sql = {(m["db_id"], norm(m["SQL"])) for m in mini}
kept, overlap = [], 0
for d in dev:
    if (d["db_id"], norm(d["question"])) in seen_q or (d["db_id"], norm(d["SQL"])) in seen_sql:
        overlap += 1
        continue
    if d["difficulty"] in ("moderate", "challenging"):
        kept.append({k: d[k] for k in ("question_id", "db_id", "question", "evidence", "SQL", "difficulty")})
out = Path(__file__).with_name("bird_dev_heldout.jsonl")
out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kept), encoding="utf-8")
print(f"dev={len(dev)} mini={len(mini)} overlapping={overlap} kept={len(kept)}")
print("dev.json sha256", hashlib.sha256(dev_path.read_bytes()).hexdigest())
print("mini sha256", hashlib.sha256(mini_path.read_bytes()).hexdigest())
