"""Demo: ask a database in Vietnamese and watch three ways of writing SQL side by side.

    uv run --locked --extra app streamlit run app/streamlit_app.py
"""
from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "demo"))

import build_retail_db  # noqa: E402
from t2s.config import RunConfig, api_settings, load_env  # noqa: E402
from t2s.db import execute  # noqa: E402
from t2s.demo import load_questions, make_example, render_schema  # noqa: E402
from t2s.evaluate import gold_rows, judge  # noqa: E402
from t2s.llm import LLM  # noqa: E402
from t2s.methods import METHODS  # noqa: E402

METHOD_LABELS = {"fixed": "Viết một lần", "refine": "Tự sửa lỗi", "agent": "Agent khám phá"}
METHOD_NOTES = {
    "fixed": "Model đọc cấu trúc bảng và câu hỏi, viết SQL một lần, không chạm vào database.",
    "refine": "Câu SQL được chạy thử; nếu lỗi hoặc không ra dòng nào, model xem kết quả và sửa lại.",
    "agent": "Model tự chạy các câu SQL chỉ-đọc để xem dữ liệu thật trước khi chốt câu trả lời.",
}
MODELS = {"Muse Spark 1.3 (mạnh)": "muse-spark-1.3-contributor", "Muse Ember 1.0 (rẻ, nhanh)": "muse-ember-1.0"}
OUTCOME_TEXT = {
    "correct": ("✅ Đúng", "Kết quả trùng với đáp án."),
    "wrong_result": ("❌ Sai", "Câu SQL chạy được nhưng kết quả khác đáp án."),
    "empty_result": ("❌ Sai", "Câu SQL không trả về dòng nào."),
    "exec_error": ("❌ Lỗi", "Câu SQL không chạy được."),
    "timeout": ("❌ Quá thời gian", "Câu SQL chạy quá giới hạn thời gian."),
    "blocked": ("⛔ Bị chặn", "Hệ thống chỉ cho phép câu lệnh đọc dữ liệu."),
    "no_sql": ("⚪ Không có SQL", "Model không đưa ra câu SQL nào."),
}
CUSTOM = "✏️ Tự nhập câu hỏi"


@st.cache_resource
def retail_database() -> tuple[Path, str]:
    path = build_retail_db.DB_PATH
    if not path.exists():
        build_retail_db.build(path)
    return path, render_schema(path, build_retail_db.DESCRIPTIONS)


@st.cache_data
def preset_questions() -> list[dict]:
    return load_questions(ROOT / "demo" / "questions_vi.jsonl")


def run_method(method: str, example, model: str, effort: str) -> dict:
    cfg = RunConfig(method=method, model=model, reasoning_effort=effort)
    key, base_url = api_settings(cfg)
    llm = LLM(key, base_url, model, effort, cfg.max_completion_tokens, cfg.seed, per_minute=600)
    start = time.monotonic()
    try:
        result = METHODS[method](example, llm, cfg)
    except Exception as e:  # shown in the page instead of crashing it
        return {"method": method, "error": f"{type(e).__name__}: {e}"}
    out = {"method": method, "result": result, "seconds": time.monotonic() - start, "cost": result.usage.cost_usd(model)}
    if result.sql:
        out["run"] = execute(example.db_path, result.sql, cfg.sql_timeout_s, max_rows=200)
    if example.gold_sql:
        out["verdict"] = judge(example.db_path, result.sql, gold_rows(example.db_path, example.gold_sql), cfg.sql_timeout_s)
    return out


def show_trace(result) -> None:
    for step in result.trace:
        kind = step.get("type")
        if kind == "run_sql":
            st.markdown(f"**Bước {step['step']} · chạy thử**")
            st.code(step.get("sql") or "", language="sql")
            st.text((step.get("result") or "")[:1200])
        elif kind == "submit":
            st.markdown(f"**Bước {step['step']} · nộp câu trả lời**")
        else:
            st.markdown(f"**Bước {step['step']} · câu trả lời**")
            st.code(step.get("sql") or "(không có SQL)", language="sql")
            if step.get("exec") and step["exec"] != "ok":
                st.warning(step["exec"])
            elif step.get("preview"):
                st.text(step["preview"])


def show_outcome(out: dict, has_gold: bool) -> None:
    method = out["method"]
    st.subheader(METHOD_LABELS[method])
    st.caption(METHOD_NOTES[method])
    if "error" in out:
        st.error(f"Gọi model thất bại: {out['error']}")
        return
    result, run = out["result"], out.get("run")
    if run is not None and run.error_type == "blocked":
        label, note = OUTCOME_TEXT["blocked"]
        st.error(f"{label} — {note}")
    elif has_gold and "verdict" in out:
        label, note = OUTCOME_TEXT.get(out["verdict"].outcome, ("❌ Sai", ""))
        (st.success if out["verdict"].ex else st.error)(f"{label} — {note}")
    elif result.sql is None:
        st.info("⚪ Model không đưa ra câu SQL nào.")
    st.code(result.sql or "(không có SQL)", language="sql")
    if run is not None and run.ok:
        st.dataframe(pd.DataFrame(run.rows[:200], columns=run.columns), width="stretch", hide_index=True)
    elif run is not None and run.error_type != "blocked":
        st.warning(run.error)
    cost = f"${out['cost']:.4f}" if out["cost"] is not None else "—"
    a, b, c, d = st.columns(4)
    a.metric("Lượt gọi model", result.usage.calls)
    b.metric("Lượt chạy SQL", result.sql_executions)
    c.metric("Chi phí ước tính", cost)
    d.metric("Thời gian", f"{out['seconds']:.0f} giây")
    with st.expander("Xem từng bước"):
        show_trace(result)


def main() -> None:
    st.set_page_config(page_title="Hỏi dữ liệu bằng tiếng Việt", layout="wide")
    load_env()
    db_path, schema = retail_database()
    questions = preset_questions()

    st.title("Hỏi dữ liệu bằng tiếng Việt")
    st.caption("Cơ sở dữ liệu giả lập của chuỗi Điện Máy Sao Việt · Text-to-SQL với ba mức tương tác với database")

    with st.sidebar:
        st.header("Thiết lập")
        model = MODELS[st.selectbox("Model", list(MODELS))]
        effort = st.select_slider("Mức suy luận", ["minimal", "low", "medium", "high"], value="medium")
        methods = [m for m in METHODS if st.checkbox(METHOD_LABELS[m], value=True, help=METHOD_NOTES[m])]
        st.divider()
        st.caption("Mọi câu lệnh đều chạy trên kết nối chỉ-đọc, giới hạn thời gian và chỉ chấp nhận SELECT.")

    labels = [f"{q['question_id']}. [{q['difficulty']}] {q['question']}" for q in questions] + [CUSTOM]
    choice = st.selectbox("Chọn câu hỏi", labels)
    preset = questions[labels.index(choice)] if choice != CUSTOM else None
    question = st.text_area("Câu hỏi", value=preset["question"] if preset else "", height=80)
    evidence = st.text_input("Ghi chú nghiệp vụ (không bắt buộc)", value=preset["evidence"] if preset else "")
    gold_sql = (preset or {}).get("SQL") or ""
    if preset and question.strip() != preset["question"]:
        gold_sql = ""  # the question was edited, the stored answer no longer applies

    if st.button("Chạy", type="primary", disabled=not (question.strip() and methods)):
        example = make_example(db_path, schema, question, evidence, gold_sql)
        with st.spinner("Đang hỏi model…"), ThreadPoolExecutor(max_workers=len(methods)) as pool:
            outcomes = list(pool.map(lambda m: run_method(m, example, model, effort), methods))
        st.session_state["outcomes"] = (outcomes, bool(gold_sql), gold_sql)

    if "outcomes" in st.session_state:
        outcomes, has_gold, shown_gold = st.session_state["outcomes"]
        for column, out in zip(st.columns(len(outcomes)), outcomes):
            with column:
                show_outcome(out, has_gold)
        if has_gold:
            with st.expander("Đáp án tham chiếu"):
                st.code(shown_gold, language="sql")

    with st.expander("Cấu trúc database gửi cho model"):
        st.code(schema, language="sql")


main()
