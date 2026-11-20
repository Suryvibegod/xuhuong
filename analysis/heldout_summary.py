"""Collect the 2026-11-14 follow-up runs into heldout/results.json for the report and decks.

    python analysis/heldout_summary.py <log dir>

Reads each run's RESULT_JSON (summary) and RECORD_JSON lines (per question) from its log, and adds the
paired comparisons of analysis/paired.py. Run ids are the OpenResearch run ids.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired import compare, read_log  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RUNS = {
    "heldout_fixed_low": ("4cb37c9f-6751-4630-942f-9a31b8d5681c", "Ember, Viết một lần, low"),
    "heldout_agent_low": ("3f2f120f-dfdd-4f12-b81e-995af44e73ea", "Ember, Agent khám phá, low"),
    "heldout_agent_checklist_low": ("50e18a04-11e1-4cce-987d-1931dc0e4026", "Ember, Agent + bảng tự kiểm, low"),
    "minidev_agent_checklist_low_run3": ("77175134-a6d9-4e18-978c-2535e891b151", "Ember, Agent + bảng tự kiểm, low (Mini-Dev, lần 3)"),
    # 2026-11-16/17 follow-up
    "heldout_fixed_low_run2": ("a3864091-becd-442a-82a0-b12fe01c27cb", "Ember, Viết một lần, low (lần 2)"),
    "heldout_agent_checklist_low_run2": ("ad5b507e-c458-41b4-8472-95f38dbf01f0", "Ember, Agent + bảng tự kiểm, low (lần 2)"),
    "minidev_agent_low": ("f19ef6b3-9ee9-484d-afdf-aea5e3a83e17", "Ember, Agent khám phá, low (Mini-Dev)"),
    "minidev_agent_checklist_low_run4": ("b1238781-03e8-4875-8836-b5238b7e1103", "Ember, Agent + bảng tự kiểm, low (Mini-Dev, lần 4)"),
    "heldout_agent_low_run2": ("76fba850-fe70-4acb-a348-e8068dbdb4dc", "Ember, Agent khám phá, low (lần 2)"),
    "minidev_agent_low_run2": ("c3a21ca0-2c55-4810-b7ea-93b49abe0880", "Ember, Agent khám phá, low (Mini-Dev, lần 2)"),
}
PAIRS = [("heldout_fixed_low", "heldout_agent_low"), ("heldout_agent_low", "heldout_agent_checklist_low"),
         ("heldout_fixed_low", "heldout_agent_checklist_low"),
         ("heldout_fixed_low_run2", "heldout_agent_low"), ("heldout_agent_low", "heldout_agent_checklist_low_run2"),
         ("minidev_agent_low", "minidev_agent_checklist_low_run3"), ("minidev_agent_low", "minidev_agent_checklist_low_run4"),
         ("minidev_agent_checklist_low_run3", "minidev_agent_checklist_low_run4")]
# Per question, the mean over the listed runs (runs missing from the log dir are skipped) (0, 0.5 or 1) is compared; bootstrap interval only.
AVERAGED = {
    "minidev: agent low -> checklist low (mean of runs 3 and 4)": (["minidev_agent_low", "minidev_agent_low_run2"], ["minidev_agent_checklist_low_run3", "minidev_agent_checklist_low_run4"]),
    "heldout: agent low -> checklist low (mean of 2 runs)": (["heldout_agent_low", "heldout_agent_low_run2"], ["heldout_agent_checklist_low", "heldout_agent_checklist_low_run2"]),
    "heldout: one shot (mean of 2 runs) -> agent low": (["heldout_fixed_low", "heldout_fixed_low_run2"], ["heldout_agent_low", "heldout_agent_low_run2"]),
}


def mean_of(per_question: dict, keys: list[str]) -> dict[int, float]:
    shared = set.intersection(*(set(per_question[k]) for k in keys))
    return {q: sum(per_question[k][q] for k in keys) / len(keys) for q in shared}


def averaged_compare(a: dict[int, float], b: dict[int, float], seed: int = 7, resamples: int = 10_000) -> dict:
    import random
    shared = sorted(set(a) & set(b))
    diffs = [b[q] - a[q] for q in shared]
    n = len(diffs)
    rng = random.Random(seed)
    boots = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(resamples))
    return {"n": n, "ex_a": round(100 * sum(a[q] for q in shared) / n, 2), "ex_b": round(100 * sum(b[q] for q in shared) / n, 2),
            "diff_pp": round(100 * sum(diffs) / n, 2),
            "ci95_pp": [round(100 * boots[int(0.025 * resamples)], 2), round(100 * boots[int(0.975 * resamples) - 1], 2)]}


def summary_of(log: Path) -> dict:
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("RESULT_JSON: "):
            return json.loads(line[len("RESULT_JSON: "):])
    raise RuntimeError(f"No RESULT_JSON in {log}")


def main() -> None:
    log_dir = Path(sys.argv[1])
    out = {"date": "2026-11-14", "dataset": "heldout/bird_dev_heldout.jsonl (BIRD dev moderate+challenging not in Mini-Dev)",
           "runs": {}, "pairs": {}}
    per_question = {}
    for key, (run_id, label) in RUNS.items():
        log = log_dir / f"{run_id}.log"
        if not log.exists():
            continue
        s = summary_of(log)
        per_question[key] = read_log(log)
        out["runs"][key] = {
            "run_id": run_id, "label": label, "n": s["n"], "ex": s["ex"],
            "ex_by_difficulty": s["ex_by_difficulty"], "outcomes": s["outcomes"], "api_errors": s["api_errors"],
            "cost_usd_per_q": s["estimated_cost_usd_per_question"], "sec_per_q": s["seconds_per_question"]["mean"],
            "calls_per_q": s["llm_calls_per_question"], "sql_runs_per_q": s["sql_executions_per_question"],
        }
    for a, b in PAIRS:
        if a in per_question and b in per_question:
            out["pairs"][f"{a} -> {b}"] = compare(per_question[a], per_question[b])
    out["averaged"] = {}
    for name, (left, right) in AVERAGED.items():
        left_ok, right_ok = [k for k in left if k in per_question], [k for k in right if k in per_question]
        if left_ok and right_ok:
            out["averaged"][name] = {**averaged_compare(mean_of(per_question, left_ok), mean_of(per_question, right_ok)),
                                     "runs_a": len(left_ok), "runs_b": len(right_ok)}
    target = ROOT / "heldout" / "results.json"
    target.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {target}: {sorted(out['runs'])}")


if __name__ == "__main__":
    main()
