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
}
PAIRS = [("heldout_fixed_low", "heldout_agent_low"), ("heldout_agent_low", "heldout_agent_checklist_low"),
         ("heldout_fixed_low", "heldout_agent_checklist_low")]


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
    target = ROOT / "heldout" / "results.json"
    target.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {target}: {sorted(out['runs'])}")


if __name__ == "__main__":
    main()
