"""Turn summary.json into the tables the report and slides use.

    uv run --locked python analysis/tables.py <results-dir>

Writes results_table.csv and results_table.md (one row per configuration, averaged over valid runs) and
marks the configurations on the accuracy/cost frontier: no other configuration is both more accurate and
cheaper. Configurations without a price (models behind a subscription gateway) are listed but not ranked.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

MODEL_NAMES = {"muse-spark-1.3-contributor": "Muse Spark 1.3", "muse-ember-1.0": "Muse Ember 1.0",
               "claude-sonnet-5-5": "Claude Sonnet 5.5",
               "ag/gemini-3.8-flash-high": "Gemini 3.8 Flash (high)",
               "ag/gemini-4-hydrogen-xhigh": "Gemini 4 Hydrogen (xhigh)"}
VARIANT_NAMES = {"fixed": "One shot", "refine": "Self-repair", "agent": "Agent", "agent+checklist": "Agent + checklist",
                 "vote3": "Agent, vote of 3", "vote3+checklist": "Agent + checklist, vote of 3"}
VARIANT_ORDER = list(VARIANT_NAMES)
EFFORT_ORDER = ["minimal", "low", "medium", "high", "max", None]


def main() -> int:
    out = Path(sys.argv[1])
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    rows = []
    for e in summary["configs"].values():
        cost = e["cost_usd_per_q"]["mean"] if e.get("cost_usd_per_q") else None
        rows.append({
            "model": MODEL_NAMES.get(e["model"], e["model"]), "variant": VARIANT_NAMES.get(e["variant"], e["variant"]),
            "effort": e["reasoning_effort"] or "built in", "runs": e["ex"]["n_runs"], "ex_mean": round(e["ex"]["mean"], 2),
            "ex_min": e["ex"]["min"], "ex_max": e["ex"]["max"], "cost_usd_per_q": cost, "sec_per_q": round(e["sec_mean"]["mean"], 1),
            "calls_per_q": round(e["calls_per_q"]["mean"], 2), "sql_runs_per_q": round(e["sql_runs_per_q"]["mean"], 2),
            "always_right": e["always_right"], "sometimes_right": e["sometimes_right"], "never_right": e["never_right"],
            "_order": (list(MODEL_NAMES).index(e["model"]) if e["model"] in MODEL_NAMES else 9,
                       VARIANT_ORDER.index(e["variant"]) if e["variant"] in VARIANT_ORDER else 9,
                       EFFORT_ORDER.index(e["reasoning_effort"]) if e["reasoning_effort"] in EFFORT_ORDER else 9),
        })
    rows.sort(key=lambda r: r["_order"])
    priced = [r for r in rows if r["cost_usd_per_q"] is not None]
    for r in rows:
        r["on_frontier"] = "" if r["cost_usd_per_q"] is None else (
            "yes" if not any((o["ex_mean"] >= r["ex_mean"] and o["cost_usd_per_q"] < r["cost_usd_per_q"])
                             or (o["ex_mean"] > r["ex_mean"] and o["cost_usd_per_q"] <= r["cost_usd_per_q"]) for o in priced if o is not r) else "no")
    fields = ["model", "variant", "effort", "runs", "ex_mean", "ex_min", "ex_max", "cost_usd_per_q", "sec_per_q", "calls_per_q",
              "sql_runs_per_q", "always_right", "sometimes_right", "never_right", "on_frontier"]
    with (out / "results_table.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    lines = ["| Model | Method | Effort | Runs | EX mean % | EX range % | USD / question | s / question | Model calls / question | On cost-accuracy frontier |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        cost = f"{r['cost_usd_per_q']:.4f}" if r["cost_usd_per_q"] is not None else "n/a"
        lines.append(f"| {r['model']} | {r['variant']} | {r['effort']} | {r['runs']} | {r['ex_mean']:.1f} | {r['ex_min']:.1f}-{r['ex_max']:.1f} | "
                     f"{cost} | {r['sec_per_q']:.0f} | {r['calls_per_q']:.1f} | {r['on_frontier']} |")
    excluded = summary.get("excluded_runs", [])
    lines += ["", f"Valid runs: {summary['n_runs']}. Runs excluded because the API failed for more than 1% of questions: {len(excluded)}.",
              f"Questions solved by at least one configuration in at least one run: {summary['solved_by_any_config']} of 500."]
    (out / "results_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
