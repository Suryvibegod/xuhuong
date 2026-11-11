"""Classify the wrong answers of one run by how their result differs from the gold result.

    uv run --locked python analysis/diagnose.py <run-log> [--show N]

Re-executes the predicted and gold SQL on the local copy of the databases (T2S_DATA_DIR). Categories:
  column_order      same rows once columns are reordered
  extra_columns     the gold columns are all there, plus more
  missing_columns   the prediction returns a subset of the gold columns
  rounding          same shape, numbers equal within 1%
  row_subset        correct columns, some gold rows missing
  row_superset      correct columns, extra rows
  other             anything else (wrong values, wrong logic)
"""
from __future__ import annotations

import itertools
import json
import sys
from collections import Counter
from pathlib import Path

from t2s.config import data_dir, load_env
from t2s.data import load_examples
from t2s.db import execute


def project(rows: list[tuple], idx: tuple[int, ...]) -> set:
    return {tuple(r[i] for i in idx) for r in rows}


def close(a, b) -> bool:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(a - b) <= 0.01 * max(abs(a), abs(b), 1e-9)
    return a == b


def classify(pred: list[tuple], gold: list[tuple]) -> str:
    if not pred or not gold:
        return "other"
    pw, gw = len(pred[0]), len(gold[0])
    gset = set(gold)
    if pw == gw and pw <= 6:
        for perm in itertools.permutations(range(pw)):
            if project(pred, perm) == gset:
                return "column_order"
    if pw > gw and pw <= 10:
        for idx in itertools.permutations(range(pw), gw):
            if project(pred, idx) == gset:
                return "extra_columns"
    if pw < gw and gw <= 10:
        pset = set(pred)
        for idx in itertools.permutations(range(gw), pw):
            if project(gold, idx) == pset:
                return "missing_columns"
    if pw == gw:
        pset = set(pred)
        if len(pred) == len(gold):
            try:
                ps, gs = sorted(pred, key=repr), sorted(gold, key=repr)
                if all(all(close(a, b) for a, b in zip(p, g)) for p, g in zip(ps, gs)):
                    return "rounding"
            except TypeError:
                pass
        if pset < gset:
            return "row_subset"
        if pset > gset:
            return "row_superset"
    return "other"


def main() -> int:
    load_env()
    log = Path(sys.argv[1])
    show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 0
    examples = {e.question_id: e for e in load_examples(data_dir())}
    records = [json.loads(line[13:]) for line in log.open(encoding="utf-8", errors="replace") if line.startswith("RECORD_JSON: ")]
    counts, shown = Counter(), Counter()
    for r in sorted(records, key=lambda r: r["question_id"]):
        if r["ex"]:
            continue
        if r["outcome"] != "wrong_result":
            counts[r["outcome"]] += 1
            continue
        e = examples[r["question_id"]]
        pred = execute(e.db_path, r["pred_sql"], 60)
        gold = execute(e.db_path, e.gold_sql, 300)
        kind = classify(pred.rows, gold.rows) if pred.ok and gold.ok else "other"
        counts[kind] += 1
        if shown[kind] < show:
            shown[kind] += 1
            print(f"--- [{kind}] qid={e.question_id} db={e.db_id}\nQ: {e.question}\nEV: {e.evidence}\nGOLD: {e.gold_sql[:400]}\n"
                  f"PRED: {r['pred_sql'][:400]}\ngold rows={len(gold.rows)} e.g. {str(gold.rows[:2])[:160]}\n"
                  f"pred rows={len(pred.rows) if pred.ok else pred.error} e.g. {str(pred.rows[:2])[:160] if pred.ok else ''}")
    wrong = sum(counts.values())
    print(f"\n{log.name}: {wrong} wrong of {len(records)}")
    for kind, n in counts.most_common():
        print(f"  {kind:<16} {n:>4}  {100 * n / wrong:5.1f}% of wrong")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    raise SystemExit(main())
