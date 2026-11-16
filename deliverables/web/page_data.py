"""Collect the numbers and the recorded demo outputs for the results page into one JSON file."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
OUT = Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "demo"))
import build_retail_db  # noqa: E402
from t2s.db import execute  # noqa: E402
from t2s.demo import load_questions  # noqa: E402

rows = list(csv.DictReader((ROOT / "experiments/results_table.csv").open(encoding="utf-8")))
table = [{"model": r["model"], "method": r["variant"] or r["method"], "effort": r["effort"], "runs": int(r["runs"]),
          "ex": float(r["ex_mean"]), "ex_min": float(r["ex_min"]), "ex_max": float(r["ex_max"]),
          "usd": float(r["cost_usd_per_q"]) if r["cost_usd_per_q"] not in ("", "None", "n/a") else None,
          "sec": float(r["sec_per_q"]) if r["sec_per_q"] not in ("", "None", "n/a") else None,
          "calls": float(r["calls_per_q"]), "frontier": r["on_frontier"].strip().lower() == "yes"} for r in rows]
heldout = json.loads((ROOT / "heldout/results.json").read_text(encoding="utf-8"))
audit = json.loads((ROOT / "heldout/audit/summary.json").read_text(encoding="utf-8"))
live = json.loads((ROOT / "verification/live-meta-low-20261114.json").read_text(encoding="utf-8"))
clar = json.loads((ROOT / "verification/live-clarify.json").read_text(encoding="utf-8"))
qs = {q["question_id"]: q for q in load_questions(ROOT / "demo/questions_vi.jsonl")}
db = build_retail_db.DB_PATH
demo = []
for qid in (11, 9, 15):
    q = qs[qid]
    ref = execute(db, q["SQL"], 30, max_rows=12) if q["SQL"] else None
    item = {"id": qid, "question": q["question"], "evidence": q["evidence"], "reference_sql": q["SQL"],
            "reference": {"columns": list(ref.columns), "rows": [list(r) for r in ref.rows]} if ref and ref.ok else None,
            "methods": []}
    for c in sorted((c for c in live["checks"] if c["question_id"] == qid), key=lambda c: ["fixed", "refine", "agent"].index(c["method"])):
        run = execute(db, c["sql"], 30, max_rows=12) if c.get("sql") else None
        item["methods"].append({"method": c["method"], "checklist": c.get("checklist", False), "outcome": c.get("outcome"),
                                "calls": c.get("calls"), "sql": c.get("sql"),
                                "result": ({"columns": list(run.columns), "rows": [list(r) for r in run.rows]} if run.ok
                                           else {"error": run.error_type}) if run else None})
    demo.append(item)
OUT.write_text(json.dumps({"table": table, "heldout": heldout, "audit": audit["label_rates_random_samples"],
                           "audit_pairs": audit["heldout_pairs_after_dropping_bad_gold"], "demo": demo,
                           "clarify": clar["cases"][0]}, ensure_ascii=False, default=str), encoding="utf-8")
print("ok", OUT.stat().st_size)

# Assemble the page: python deliverables/web/page_data.py <repo> <data.json>, then
#   template.html with __DATA__ replaced by the JSON (with "</" escaped as "<\/") -> text-to-sql-co5179.html
