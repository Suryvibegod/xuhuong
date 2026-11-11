"""Collect finished runs from their logs into tidy tables.

    uv run --locked python analysis/collect.py <run-logs-dir> <out-dir>

A run counts when its log holds a CONFIG line, a RESULT_JSON line and one RECORD_JSON line per question,
and none of its questions failed because of an API error.
Outputs: runs.csv (one row per run), records.csv (one row per run and question), summary.json (aggregates
over repeated runs of the same configuration).
"""
from __future__ import annotations

import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

METHOD_ORDER = {"fixed": 0, "refine": 1, "agent": 2, "vote": 3}
N = 500
MAX_API_ERRORS = 5  # up to 1% of questions may fail on the API; they stay in the run, scored as wrong


def read_run(path: Path) -> dict | None:
    config = result = None
    records = []
    with path.open(encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("CONFIG: "):
                config = json.loads(line[8:])
            elif line.startswith("RECORD_JSON: "):
                records.append(json.loads(line[13:]))
            elif line.startswith("RESULT_JSON: "):
                result = json.loads(line[13:])
    if not (config and result) or len(records) != result["n"]:
        return None
    return {"config": config, "result": result, "records": records}


def variant_of(cfg: dict) -> str:
    """Method name as reported: agent+checklist, vote3, vote3+checklist, ..."""
    name = cfg["method"]
    if name == "vote":
        members = cfg.get("vote", {}).get("members")
        name = "vote" + (str(sum(int(m["k"]) for m in members)) if members else str(cfg.get("vote", {}).get("k", 3)))
    if cfg["method"] in ("agent", "vote") and cfg.get("agent", {}).get("checklist"):
        name += "+checklist"
    return name


def key_of(cfg: dict) -> str:
    return f"{cfg['model']}|{variant_of(cfg)}|{cfg['reasoning_effort']}"


def mean_sd(values: list[float]) -> dict:
    return {"mean": round(statistics.mean(values), 4), "sd": round(statistics.stdev(values), 4) if len(values) > 1 else None,
            "min": round(min(values), 4), "max": round(max(values), 4), "n_runs": len(values)}


def refine_counts(records: list[dict]) -> tuple[int, int, int]:
    """(first answers that were right, repairs tried, repairs that ended right).

    A question that needed a repair had a first answer that failed to run or returned nothing, so that
    first answer was wrong: every gold query returns rows.
    """
    first = sum(1 for x in records if x["ex"] and x["rounds"] == 1)
    tried = sum(1 for x in records if x["rounds"] > 1)
    fixed = sum(1 for x in records if x["rounds"] > 1 and x["ex"])
    return first, tried, fixed


def main() -> int:
    logs, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    runs, excluded = [], []
    for path in sorted(logs.glob("*.log")):
        if path.name.endswith(".supervisor.log"):
            continue
        run = read_run(path)
        if not run or run["result"]["n"] != N:
            continue
        if run["result"]["api_errors"] > MAX_API_ERRORS:
            # The API failed for some questions, so the score is not a measurement of the method. Never averaged in.
            excluded.append((run["config"]["run_id"], key_of(run["config"]), run["result"]["api_errors"]))
            continue
        runs.append(run)
    runs.sort(key=lambda r: (r["config"]["model"], METHOD_ORDER[r["config"]["method"]], variant_of(r["config"]), r["config"]["reasoning_effort"],
                             r["config"]["run_id"]))

    with (out / "runs.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["run_id", "commit", "model", "method", "variant", "reasoning_effort", "n", "ex", "ex_first_answer", "repairs_tried",
                    "repairs_fixed", "calls_per_q", "sql_runs_per_q", "cost_usd", "cost_usd_per_q", "sec_mean", "sec_median", "sec_p95",
                    "prompt_tokens", "cached_tokens", "completion_tokens", "reasoning_tokens", "outcomes", "api_errors"])
        for r in runs:
            c, s = r["config"], r["result"]
            first, tried, fixed = refine_counts(r["records"]) if c["method"] == "refine" else ("", "", "")
            w.writerow([c["run_id"], c.get("commit"), c["model"], c["method"], variant_of(c), c["reasoning_effort"], s["n"], s["ex"],
                        round(100 * first / s["n"], 2) if first != "" else "", tried, fixed,
                        s["llm_calls_per_question"], s["sql_executions_per_question"], s["estimated_cost_usd"],
                        s["estimated_cost_usd_per_question"], s["seconds_per_question"]["mean"], s["seconds_per_question"]["median"],
                        s["seconds_per_question"]["p95"], s["tokens"]["prompt"], s["tokens"]["cached"], s["tokens"]["completion"],
                        s["tokens"]["reasoning"], json.dumps(s["outcomes"]), s["api_errors"]])

    with (out / "records.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["run_id", "model", "method", "reasoning_effort", "question_id", "db_id", "difficulty", "ex", "outcome", "rounds",
                    "sql_executions", "stop_reason", "calls", "prompt_tokens", "completion_tokens", "cost_usd", "seconds"])
        for r in runs:
            c = r["config"]
            for x in sorted(r["records"], key=lambda x: x["question_id"]):
                w.writerow([c["run_id"], c["model"], c["method"], c["reasoning_effort"], x["question_id"], x["db_id"], x["difficulty"],
                            x["ex"], x["outcome"], x["rounds"], x["sql_executions"], x["stop_reason"], x["usage"]["calls"],
                            x["usage"]["prompt_tokens"], x["usage"]["completion_tokens"], x["cost_usd"], x["seconds"]])

    groups = defaultdict(list)
    for r in runs:
        groups[key_of(r["config"])].append(r)
    summary = {"configs": {}, "n_runs": len(runs),
               "excluded_runs": [{"run_id": r, "config": k, "api_errors": n} for r, k, n in excluded]}
    solve = {}  # config -> question -> share of runs that got it right
    for key, rs in groups.items():
        per_q = defaultdict(list)
        for r in rs:
            for x in r["records"]:
                per_q[x["question_id"]].append(x["ex"])
        solve[key] = {q: sum(v) / len(v) for q, v in per_q.items()}
        by_db, by_diff, outcomes = defaultdict(list), defaultdict(list), Counter()
        for r in rs:
            for name, v in r["result"]["ex_by_db"].items():
                by_db[name].append(v["ex"])
            for name, v in r["result"]["ex_by_difficulty"].items():
                by_diff[name].append(v["ex"])
            outcomes.update(r["result"]["outcomes"])
        cfg = rs[0]["config"]
        entry = {
            "model": cfg["model"], "method": cfg["method"], "variant": variant_of(cfg), "reasoning_effort": cfg["reasoning_effort"],
            "run_ids": [r["config"]["run_id"] for r in rs],
            "ex": mean_sd([r["result"]["ex"] for r in rs]),
            # None for models without a per-token price (subscription gateway)
            "cost_usd_per_q": (mean_sd([r["result"]["estimated_cost_usd_per_question"] for r in rs])
                               if all(r["result"]["estimated_cost_usd_per_question"] is not None for r in rs) else None),
            "sec_mean": mean_sd([r["result"]["seconds_per_question"]["mean"] for r in rs]),
            "sec_median": mean_sd([r["result"]["seconds_per_question"]["median"] for r in rs]),
            "calls_per_q": mean_sd([r["result"]["llm_calls_per_question"] for r in rs]),
            "sql_runs_per_q": mean_sd([r["result"]["sql_executions_per_question"] for r in rs]),
            "ex_by_db": {k: round(statistics.mean(v), 2) for k, v in sorted(by_db.items())},
            "ex_by_difficulty": {k: round(statistics.mean(v), 2) for k, v in sorted(by_diff.items())},
            "outcomes_share": {k: round(100 * v / (N * len(rs)), 2) for k, v in outcomes.most_common()},
            "always_right": sum(1 for v in solve[key].values() if v == 1.0),
            "never_right": sum(1 for v in solve[key].values() if v == 0.0),
            "sometimes_right": sum(1 for v in solve[key].values() if 0.0 < v < 1.0),
        }
        if cfg["method"] == "refine":
            counts = [refine_counts(r["records"]) for r in rs]
            entry["refine_first_answer_ex"] = mean_sd([100 * c[0] / N for c in counts])
            entry["repairs_tried_per_run"] = round(statistics.mean(c[1] for c in counts), 1)
            entry["repairs_fixed_per_run"] = round(statistics.mean(c[2] for c in counts), 1)
        summary["configs"][key] = entry
    summary["solved_by_any_config"] = sum(1 for q in range(N) if any(s.get(q, 0) > 0 for s in solve.values()))
    summary["solve_rate"] = {k: {str(q): round(v, 3) for q, v in sorted(s.items())} for k, s in solve.items()}
    (out / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")

    print(f"{len(runs)} valid runs; excluded for API errors: {[(r[:8], k, n) for r, k, n in excluded]}")
    for key, e in summary["configs"].items():
        ex = e["ex"]
        extra = ""
        if "refine_first_answer_ex" in e:
            extra = f"  first-answer EX={e['refine_first_answer_ex']['mean']:.2f} repairs {e['repairs_fixed_per_run']}/{e['repairs_tried_per_run']}"
        print(f"{key:<46} runs={ex['n_runs']} EX={ex['mean']:.2f} sd={ex['sd']} [{ex['min']}, {ex['max']}] "
              f"$/q={e['cost_usd_per_q']['mean'] if e['cost_usd_per_q'] else float('nan'):.5f} sec={e['sec_mean']['mean']:.1f} calls={e['calls_per_q']['mean']:.2f}{extra}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
