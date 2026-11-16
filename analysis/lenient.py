"""Strict EX next to a lenient variant, re-executed locally from the predicted SQL in run logs.

    python analysis/lenient.py <out.json> NAME=minidev|heldout=path/to/run.log ...

Strict: the official rule, set(predicted rows) == set(gold rows).
Lenient: the same after (1) rounding every number to 2 decimals and (2) ignoring column order inside a row.
Both are computed here from the logged SQL on the local databases, so strict is also a check that the
local re-execution reproduces the logged score.
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from t2s.config import data_dir  # noqa: E402
from t2s.data import load_examples, load_heldout  # noqa: E402
from t2s.db import execute  # noqa: E402

TIMEOUT_S = 30


def norm_value(v):
    if isinstance(v, float):
        r = round(v, 2)
        return int(r) if r == int(r) else r
    return v


def lenient_rows(rows) -> set:
    return {tuple(sorted((norm_value(v) for v in row), key=lambda x: (type(x).__name__, repr(x)))) for row in rows}


def records(path: Path) -> dict[int, dict]:
    out = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("RECORD_JSON: "):
            r = json.loads(line[len("RECORD_JSON: "):])
            out[r["question_id"]] = r
    return out


def main() -> None:
    out_path = Path(sys.argv[1])
    examples = {"minidev": {e.question_id: e for e in load_examples(data_dir())},
                "heldout": {e.question_id: e for e in load_heldout(data_dir())}}
    gold_cache: dict[tuple[str, int], object] = {}

    def gold(split, qid):
        key = (split, qid)
        if key not in gold_cache:
            e = examples[split][qid]
            gold_cache[key] = execute(e.db_path, e.gold_sql, 300)
        return gold_cache[key]

    result = {}
    for spec in sys.argv[2:]:
        name, split, path = spec.split("=", 2)
        recs = records(Path(path))

        def judge(item):
            qid, r = item
            e = examples[split][qid]
            g = gold(split, qid)
            if r["outcome"] == "api_error" or not g.ok:
                return qid, None, None, r["ex"]
            if not r.get("pred_sql"):
                return qid, 0, 0, r["ex"]
            p = execute(e.db_path, r["pred_sql"], TIMEOUT_S)
            if not p.ok:
                return qid, 0, 0, r["ex"]
            return qid, int(set(p.rows) == set(g.rows)), int(lenient_rows(p.rows) == lenient_rows(g.rows)), r["ex"]

        with ThreadPoolExecutor(8) as pool:
            rows = [x for x in pool.map(judge, recs.items()) if x[1] is not None]
        n = len(rows)
        strict = sum(x[1] for x in rows)
        lenient = sum(x[2] for x in rows)
        mismatch = sum(1 for x in rows if x[1] != x[3])
        result[name] = {"split": split, "log": Path(path).stem, "n": n,
                        "strict_ex": round(100 * strict / n, 2), "lenient_ex": round(100 * lenient / n, 2),
                        "gained_by_lenient": lenient - strict, "strict_disagrees_with_log": mismatch,
                        "lenient_correct": sorted(x[0] for x in rows if x[2])}
        print(f"{name}: n={n} strict={result[name]['strict_ex']} lenient={result[name]['lenient_ex']} "
              f"(+{lenient - strict}) log-mismatch={mismatch}", flush=True)
    out_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
