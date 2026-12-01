"""Gemini 4 Hydrogen (xhigh): all four methods compared on the questions each pair shares.

    python analysis/gemini4_partial.py <one-shot.jsonl> <self-repair.jsonl> <agent.log> <agent-checklist.log>

The agent runs cover all 500 questions. The one-shot and self-repair runs stopped when the gateway quota ran
out (one shot: questions 0-408, self-repair: 0-360), so those two are compared pairwise on the shared
questions only. Writes experiments/gemini4_records.csv (question, method, ex, outcome) and
experiments/gemini4_summary.json (EX per method with its question count, EX of all four on their common questions, paired McNemar comparisons).
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METHODS = ["one_shot", "self_repair", "agent", "agent_checklist"]


def from_jsonl(path: str) -> dict[int, dict]:
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            if r.get("outcome") != "api_error":
                out[r["question_id"]] = r
    return out


def from_log(path: str) -> dict[int, dict]:
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("RECORD_JSON: "):
                r = json.loads(line[13:])
                out[r["question_id"]] = r
    return out


def mcnemar_p(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def main() -> int:
    data = dict(zip(METHODS, [from_jsonl(sys.argv[1]), from_jsonl(sys.argv[2]), from_log(sys.argv[3]), from_log(sys.argv[4])]))
    for m in ("agent", "agent_checklist"):
        assert len(data[m]) == 500 and not any(r["outcome"] == "api_error" for r in data[m].values()), m
    with (ROOT / "experiments/gemini4_records.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["method", "question_id", "db_id", "ex", "outcome"])
        for m in METHODS:
            for q in sorted(data[m]):
                r = data[m][q]
                w.writerow([m, q, r["db_id"], r["ex"], r["outcome"]])
    summary = {"model": "ag/gemini-4-hydrogen-xhigh", "methods": {}, "pairs": {}}
    for m in METHODS:
        d = data[m]
        summary["methods"][m] = {"n": len(d), "ex": round(100 * sum(r["ex"] for r in d.values()) / len(d), 2),
                                 "question_ids": f"{min(d)}-{max(d)}"}
    # Normalized view: every method scored on the questions all four share (the slides use this).
    common = sorted(set.intersection(*(set(data[m]) for m in METHODS)))
    summary["common"] = {"n": len(common), "question_ids": f"{min(common)}-{max(common)}",
                         "ex": {m: round(100 * sum(data[m][q]["ex"] for q in common) / len(common), 2) for m in METHODS},
                         "mcnemar_p_from_one_shot": {}}
    for m in METHODS[1:]:
        only_a = sum(1 for q in common if data["one_shot"][q]["ex"] and not data[m][q]["ex"])
        only_b = sum(1 for q in common if data[m][q]["ex"] and not data["one_shot"][q]["ex"])
        summary["common"]["mcnemar_p_from_one_shot"][m] = round(mcnemar_p(only_a, only_b), 3)
    for a, b in [("one_shot", "self_repair"), ("one_shot", "agent"), ("one_shot", "agent_checklist"),
                 ("self_repair", "agent"), ("self_repair", "agent_checklist"), ("agent", "agent_checklist")]:
        qs = sorted(set(data[a]) & set(data[b]))
        xa = [data[a][q]["ex"] for q in qs]
        xb = [data[b][q]["ex"] for q in qs]
        only_a = sum(1 for x, y in zip(xa, xb) if x and not y)
        only_b = sum(1 for x, y in zip(xa, xb) if y and not x)
        summary["pairs"][f"{a} -> {b}"] = {"n": len(qs), "ex_a": round(100 * sum(xa) / len(qs), 2),
                                            "ex_b": round(100 * sum(xb) / len(qs), 2),
                                            "diff_pp": round(100 * (sum(xb) - sum(xa)) / len(qs), 2),
                                            "only_a": only_a, "only_b": only_b, "mcnemar_p": round(mcnemar_p(only_a, only_b), 3)}
    (ROOT / "experiments/gemini4_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
