"""Paired comparison of runs on the same questions, from their run logs (RECORD_JSON lines).

    python analysis/paired.py NAME=run.log NAME=run.log ... [--pairs A:B A:C] [--out file.json]

For each pair: EX of both on the shared questions, questions only A solved / only B solved,
an exact two-sided McNemar test on those discordant questions, and a 95% bootstrap interval
(10,000 resamples of questions, fixed seed) for the EX difference B - A.
"""
from __future__ import annotations

import argparse
import json
import random
from math import comb
from pathlib import Path


def read_log(path: Path) -> dict[int, int]:
    out = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("RECORD_JSON: "):
            r = json.loads(line[len("RECORD_JSON: "):])
            if r["outcome"] != "api_error":  # unanswered by the API: excluded from both sides of every pair
                out[r["question_id"]] = int(r["ex"])
    return out


def mcnemar_exact(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def compare(a: dict[int, int], b: dict[int, int], seed: int = 7, resamples: int = 10_000) -> dict:
    shared = sorted(set(a) & set(b))
    diffs = [b[q] - a[q] for q in shared]
    only_a = sum(1 for d in diffs if d < 0)
    only_b = sum(1 for d in diffs if d > 0)
    rng = random.Random(seed)
    n = len(shared)
    boots = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(resamples))
    return {
        "n": n,
        "ex_a": round(100 * sum(a[q] for q in shared) / n, 2),
        "ex_b": round(100 * sum(b[q] for q in shared) / n, 2),
        "diff_pp": round(100 * sum(diffs) / n, 2),
        "ci95_pp": [round(100 * boots[int(0.025 * resamples)], 2), round(100 * boots[int(0.975 * resamples) - 1], 2)],
        "only_a_correct": only_a,
        "only_b_correct": only_b,
        "mcnemar_p": round(mcnemar_exact(only_a, only_b), 6),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("runs", nargs="+", help="NAME=path/to/run.log")
    parser.add_argument("--pairs", nargs="*", default=None, help="A:B pairs by NAME (default: consecutive)")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    runs = {}
    for spec in args.runs:
        name, path = spec.split("=", 1)
        runs[name] = read_log(Path(path))
    names = list(runs)
    pairs = [p.split(":") for p in args.pairs] if args.pairs else list(zip(names, names[1:]))
    result = {"runs": {k: {"n": len(v), "ex": round(100 * sum(v.values()) / len(v), 2)} for k, v in runs.items()},
              "pairs": {f"{a} -> {b}": compare(runs[a], runs[b]) for a, b in pairs}}
    text = json.dumps(result, indent=2, ensure_ascii=False)
    print(text)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
