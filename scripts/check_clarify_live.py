"""Live check of the demo's clarification step with the recommended model: does it ask only when it should?

    python scripts/check_clarify_live.py [--output verification/live-clarify.json]

Three questions on the synthetic retail database: one with several reasonable readings and two that are
clear (one preset question, and preset question 11 whose business note defines net revenue). Calls the
Meta API (needs META_API_KEY); the key is never printed.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "demo"))
import build_retail_db  # noqa: E402
from t2s.clarify import clarify  # noqa: E402
from t2s.config import RunConfig, api_settings, load_env  # noqa: E402
from t2s.demo import load_questions, render_schema  # noqa: E402
from t2s.llm import LLM  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument("--output", type=Path, default=ROOT / "verification/live-clarify.json")
args = parser.parse_args()
load_env()
recommended = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))["recommended"]
cfg = RunConfig(model=recommended["model"], reasoning_effort=recommended["reasoning_effort"])
key, url = api_settings(cfg)
db = build_retail_db.DB_PATH
if not db.exists():
    build_retail_db.build(db)
schema = render_schema(db, build_retail_db.DESCRIPTIONS)
presets = {q["question_id"]: q for q in load_questions(ROOT / "demo/questions_vi.jsonl")}
cases = [
    {"name": "ambiguous: best store", "expect_ambiguous": True,
     "question": "Cửa hàng nào bán tốt nhất trong tháng 9/2026?", "evidence": ""},
    {"name": "clear: preset 1", "expect_ambiguous": False,
     "question": presets[1]["question"], "evidence": presets[1]["evidence"]},
    {"name": "clear: preset 11 with its note", "expect_ambiguous": False,
     "question": presets[11]["question"], "evidence": presets[11]["evidence"]},
]
llm = LLM(key, url, cfg.model, cfg.reasoning_effort, 4000, cfg.seed, max_retries=2, request_timeout_s=90)
for case in cases:
    c = clarify(llm, schema, case["question"], case["evidence"])
    case.update(ambiguous=c.ambiguous, asked=c.question, options=c.options, as_expected=c.ambiguous == case["expect_ambiguous"])
    print(json.dumps({k: case[k] for k in ("name", "ambiguous", "as_expected", "asked", "options")}, ensure_ascii=True), flush=True)
args.output.parent.mkdir(parents=True, exist_ok=True)
args.output.write_text(json.dumps({"model": cfg.model, "effort": cfg.reasoning_effort,
                                   "purpose": "Live check of the demo clarification step; not a benchmark",
                                   "cases": cases}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("AS_EXPECTED", sum(c["as_expected"] for c in cases), "OF", len(cases))
