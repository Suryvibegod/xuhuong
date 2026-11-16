"""Unblind the gold-label audit and summarise it.

    python analysis/audit_summary.py <key.jsonl> <log dir> <out.json>

1. Share of gold SQL judged wrong / debatable on the random samples of each benchmark (Wilson 95% CI).
2. Paired comparisons between the first held-out runs, recomputed after dropping questions whose gold
   SQL was judged wrong (and, separately, wrong or debatable). Every question on which these runs
   disagree is in the audit, so the discordant counts of McNemar's test are complete.
3. Agreement with the earlier 20-question reading (heldout/error_audit_agent_no_checklist.md).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired import mcnemar_exact, read_log  # noqa: E402

RUNS = {"fixed": "4cb37c9f-6751-4630-942f-9a31b8d5681c", "agent": "3f2f120f-dfdd-4f12-b81e-995af44e73ea",
        "checklist": "50e18a04-11e1-4cce-987d-1931dc0e4026"}
EARLIER = {1185: "model", 1287: "gold", 1520: "unclear", 330: "gold", 1023: "gold", 1399: "gold", 1285: "unclear",
           672: "gold", 207: "gold", 1295: "gold", 1170: "gold", 273: "model", 1225: "gold", 125: "gold",
           1113: "gold", 881: "model", 1235: "unclear", 118: "gold", 1298: "gold", 970: "gold"}


def wilson(k: int, n: int) -> list[float]:
    if n == 0:
        return [0.0, 0.0]
    z, p = 1.96, k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(100 * (centre - half), 1), round(100 * (centre + half), 1)]


def main() -> None:
    key = {k["case"]: k for k in map(json.loads, Path(sys.argv[1]).read_text(encoding="utf-8").splitlines())}
    log_dir, out = Path(sys.argv[2]), Path(sys.argv[3])
    labels = {}
    for f in sorted((ROOT / "heldout/audit").glob("labels_batch*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                labels[r["case"]] = r
    assert set(labels) == set(key), "labels and key cover different cases"
    rows = [{**key[c], **labels[c]} for c in key]

    rates = {}
    for bench in ("minidev", "heldout"):
        sample = [r for r in rows if r["benchmark"] == bench and r["group"] == "random"]
        n = len(sample)
        wrong = sum(r["label"] == "wrong" for r in sample)
        debatable = sum(r["label"] == "debatable" for r in sample)
        issues = {}
        for r in sample:
            if r["label"] != "correct":
                issues[r["issue"]] = issues.get(r["issue"], 0) + 1
        rates[bench] = {"n": n, "wrong": wrong, "debatable": debatable,
                        "wrong_pct": round(100 * wrong / n, 1), "wrong_ci95": wilson(wrong, n),
                        "wrong_or_debatable_pct": round(100 * (wrong + debatable) / n, 1),
                        "wrong_or_debatable_ci95": wilson(wrong + debatable, n),
                        "issues": dict(sorted(issues.items(), key=lambda kv: -kv[1]))}

    held = {r["question_id"]: r["label"] for r in rows if r["benchmark"] == "heldout"}
    logs = {name: read_log(log_dir / f"{rid}.log") for name, rid in RUNS.items()}
    pairs = {}
    for a, b in (("fixed", "agent"), ("agent", "checklist"), ("fixed", "checklist")):
        shared = sorted(set(logs[a]) & set(logs[b]))
        disc = [q for q in shared if logs[a][q] != logs[b][q]]
        assert all(q in held for q in disc), "a discordant question is missing from the audit"
        result = {}
        for name, drop in (("all", set()), ("drop_wrong", {"wrong"}), ("drop_wrong_or_debatable", {"wrong", "debatable"})):
            kept = [q for q in disc if held[q] not in drop]
            only_a = sum(1 for q in kept if logs[a][q] > logs[b][q])
            only_b = sum(1 for q in kept if logs[b][q] > logs[a][q])
            result[name] = {"only_a_correct": only_a, "only_b_correct": only_b,
                            "net_questions_b_minus_a": only_b - only_a, "mcnemar_p": round(mcnemar_exact(only_a, only_b), 4),
                            "discordant_dropped": len(disc) - len(kept)}
        pairs[f"{a} -> {b}"] = result

    earlier = []
    for qid, mine in EARLIER.items():
        if qid in held:
            earlier.append({"question_id": qid, "earlier": mine, "auditor": held[qid]})
    agree = sum(1 for e in earlier if (e["earlier"] == "gold") == (e["auditor"] != "correct"))
    summary = {"label_rates_random_samples": rates, "heldout_pairs_after_dropping_bad_gold": pairs,
               "earlier_reading_overlap": {"n": len(earlier), "agree_on_gold_problem": agree, "cases": earlier},
               "auditor": "Claude Sonnet 5.5, three sessions, blind to benchmark; rubric heldout/audit/RUBRIC.md"}
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1, ensure_ascii=True))


if __name__ == "__main__":
    main()
