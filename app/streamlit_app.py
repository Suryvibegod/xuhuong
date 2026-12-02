"""Demo: ask a database in Vietnamese and watch three ways of writing SQL side by side.

    uv run --locked --extra app streamlit run app/streamlit_app.py
"""
from __future__ import annotations

import sys
import time
import json
from html import escape
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
PROJECT = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
RECOMMENDED = PROJECT["recommended"]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "demo"))

import build_retail_db  # noqa: E402
from t2s.clarify import clarify, with_answer  # noqa: E402
from t2s.config import RunConfig, api_settings, load_env  # noqa: E402
from t2s.db import execute  # noqa: E402
from t2s.demo import load_questions, make_example, render_schema  # noqa: E402
from t2s.evaluate import gold_rows, judge  # noqa: E402
from t2s.llm import LLM, AnthropicLLM  # noqa: E402
from t2s.methods import METHODS  # noqa: E402

METHOD_LABELS = {"fixed": "Viết một lần", "refine": "Tự sửa lỗi", "agent": "Agent khám phá"}
METHOD_NOTES = {
    "fixed": "Model đọc cấu trúc bảng và câu hỏi, viết SQL một lần, không chạm vào database.",
    "refine": "Câu SQL được chạy thử; nếu lỗi hoặc không ra dòng nào, model xem kết quả và sửa lại.",
    "agent": "Model tự chạy các câu SQL chỉ-đọc để xem dữ liệu thật trước khi chốt câu trả lời.",
}
MODELS = {"Muse Ember 1.0": "muse-ember-1.0", "Muse Spark 1.3 Contributor": "muse-spark-1.3-contributor",
          "Claude Sonnet 5.5 (Anthropic)": "claude-sonnet-5-5"}


def make_client(model: str, effort: str, max_tokens: int, seed, timeout_s: float):
    """Meta models through the OpenAI-compatible Meta API; Claude through the Anthropic SDK (ANTHROPIC_API_KEY)."""
    if model.startswith("claude-"):
        key, _ = api_settings(RunConfig(model=model, api_key_env="ANTHROPIC_API_KEY"))
        claude_effort = "low" if effort == "minimal" else effort  # Claude has no "minimal" level
        return AnthropicLLM(key, model, claude_effort, max_tokens, per_minute=60, max_retries=2, request_timeout_s=timeout_s)
    key, base_url = api_settings(RunConfig(model=model, reasoning_effort=effort))
    return LLM(key, base_url, model, effort, max_tokens, seed, per_minute=120, max_retries=2, request_timeout_s=timeout_s)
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
MODE_REFERENCE = "Xem dữ liệu mẫu (không cần API)"
MODE_LIVE = "Chạy model trực tiếp"
MODE_REPLAY = "Phát lại lần gọi Meta đã ghi"
RECORDING = ROOT / "verification" / "live-meta-low-20261114.json"
RECORDED_TEXT = {
    "correct": ("✅ Đúng", "Kết quả trùng với đáp án."),
    "exec_error": ("❌ Lỗi", "Câu SQL không chạy được."),
    "wrong_result": ("❌ Sai", "Câu SQL chạy được nhưng kết quả khác đáp án."),
    "empty_result": ("❌ Sai", "Câu SQL không trả về dòng nào."),
    "blocked": ("⛔ Bị chặn", "Model viết lệnh DELETE; lớp chỉ đọc đã chặn."),
    "read_only_query": ("ℹ️ Không xoá", "Model trả về câu SELECT chỉ đọc thay vì lệnh xoá."),
}


def show_rows(rows, columns):
    """Escaped table; avoids optional Arrow native DLLs for small demo results."""
    headers = "".join(f"<th>{escape(str(c))}</th>" for c in columns)
    body = "".join("<tr>" + "".join(f"<td>{escape('NULL' if v is None else str(v))}</td>" for v in row) + "</tr>" for row in rows)
    st.html('<div style="overflow:auto;max-height:420px"><table style="border-collapse:collapse;width:100%">'
            '<style>th,td{padding:6px 10px;border:1px solid #ddd;text-align:left}th{background:#f0f2f6;color:#111}</style>'
            f'<thead><tr>{headers}</tr></thead><tbody>{body}</tbody></table></div>')


@st.cache_resource
def retail_database() -> tuple[Path, str]:
    path = build_retail_db.DB_PATH
    if not path.exists():
        build_retail_db.build(path)
    return path, render_schema(path, build_retail_db.DESCRIPTIONS)


@st.cache_data
def preset_questions() -> list[dict]:
    return load_questions(ROOT / "demo" / "questions_vi.jsonl")


def run_method(method: str, example, model: str, effort: str, checklist: bool = True) -> dict:
    cfg = RunConfig(method=method, model=model, reasoning_effort=effort)
    cfg.agent["checklist"] = checklist
    start = time.monotonic()
    for attempt in (1, 2):
        try:
            llm = make_client(model, effort, cfg.max_completion_tokens, cfg.seed, 180 if model.startswith("claude-") else 90)
            result = METHODS[method](example, llm, cfg)
            break
        except (RuntimeError, ValueError) as e:  # missing key or bad setting: retrying cannot help
            return {"method": method, "error": f"{type(e).__name__}: {e}"}
        except Exception as e:  # transient failure: one fresh attempt, then shown in the page
            if attempt == 2:
                return {"method": method, "error": f"{type(e).__name__}: {e} (đã thử lại 1 lần)"}
    out = {"method": method, "checklist": checklist if method == "agent" else False, "result": result, "seconds": time.monotonic() - start, "cost": result.usage.cost_usd(model)}
    try:
        if result.sql:
            out["run"] = execute(example.db_path, result.sql, cfg.sql_timeout_s, max_rows=200)
        if example.gold_sql:
            out["verdict"] = judge(example.db_path, result.sql, gold_rows(example.db_path, example.gold_sql), cfg.sql_timeout_s)
    except Exception as e:
        return {"method": method, "error": f"{type(e).__name__}: {e}"}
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
    st.subheader("Agent + bảng tự kiểm" if method == "agent" and out.get("checklist") else METHOD_LABELS[method])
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
        show_rows(run.rows[:200], run.columns)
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


def ask_clarification(schema: str, question: str, evidence: str, model: str, effort: str) -> dict:
    """One model call; on any failure the demo proceeds with the question as typed."""
    cfg = RunConfig(model=model, reasoning_effort=effort)
    try:
        llm = make_client(model, effort, 4000, cfg.seed, 60)
        result = clarify(llm, schema, question, evidence)
    except Exception as e:  # noqa: BLE001
        return {"ambiguous": False, "error": f"{type(e).__name__}: {str(e)[:120]}"}
    return {"ambiguous": result.ambiguous, "question": result.question, "options": result.options}


@st.cache_data
def recorded_checks() -> dict:
    try:
        return json.loads(RECORDING.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def show_replay(db_path: Path, preset: dict | None) -> None:
    data = recorded_checks()
    checks = [c for c in data.get("checks", []) if preset and c["question_id"] == preset["question_id"]]
    st.info("Đây là đầu ra thật của Meta API ghi lại ngày 14/11/2026 (Ember, mức low, Agent bật bảng tự kiểm). "
            "Không gọi model lúc này; SQL đã ghi được chạy lại trên database để hiện kết quả. "
            "Dùng khi mất mạng; đầu ra khi gọi trực tiếp có thể khác.")
    if not checks:
        st.caption("Chỉ có bản ghi cho câu 9, 11 và 15.")
        return
    order = {"fixed": 0, "refine": 1, "agent": 2}
    checks.sort(key=lambda c: order.get(c["method"], 9))
    for column, check in zip(st.columns(len(checks)), checks):
        with column:
            method = check["method"]
            st.subheader("Agent + bảng tự kiểm" if method == "agent" and check.get("checklist") else METHOD_LABELS[method])
            st.caption(METHOD_NOTES[method])
            if not check.get("api_ok"):
                st.error(f"Lần ghi này gọi model thất bại: {check.get('error_type')}")
                continue
            label, note = RECORDED_TEXT.get(check.get("outcome"), ("•", check.get("outcome", "")))
            (st.success if check.get("outcome") == "correct" else st.error if label.startswith(("❌", "⛔")) else st.info)(f"{label} — {note}")
            st.code(check.get("sql") or "(không có SQL)", language="sql")
            if check.get("sql"):
                run = execute(db_path, check["sql"], 30, max_rows=200)
                if run.ok:
                    show_rows(run.rows[:200], run.columns)
                elif run.error_type != "blocked":
                    st.warning(run.error)
            st.metric("Lượt gọi model", check.get("calls", 0))


def main() -> None:
    st.set_page_config(page_title="Hỏi dữ liệu bằng tiếng Việt", layout="wide")
    load_env()
    db_path, schema = retail_database()
    questions = preset_questions()

    st.title("Hỏi dữ liệu bằng tiếng Việt")
    st.caption("Cơ sở dữ liệu giả lập của chuỗi Điện Máy Sao Việt · Text-to-SQL với ba mức tương tác với database")
    mode = st.radio("Chế độ", [MODE_REFERENCE, MODE_LIVE, MODE_REPLAY], horizontal=True)

    with st.sidebar:
        st.header("Thiết lập")
        model = MODELS[st.selectbox("Model", list(MODELS), index=list(MODELS.values()).index(RECOMMENDED["model"]))]
        effort = st.select_slider("Mức suy luận", ["minimal", "low", "medium", "high"], value=RECOMMENDED["reasoning_effort"])
        methods = [m for m in METHOD_LABELS if st.checkbox(METHOD_LABELS[m], value=True, help=METHOD_NOTES[m])]
        checklist = st.checkbox("Bảng tự kiểm cho Agent", value=RECOMMENDED["checklist"])
        ask = st.checkbox("Cho model hỏi lại khi câu hỏi mơ hồ", value=False,
                          help="Một lượt gọi model trước khi chạy: nếu câu hỏi có nhiều cách hiểu, model hỏi lại và lựa chọn của bạn được thêm vào ghi chú nghiệp vụ.")
        st.divider()
        st.caption("Mọi câu lệnh đều chạy trên kết nối chỉ-đọc, giới hạn thời gian và chỉ chấp nhận SELECT.")

    labels = [f"{q['question_id']}. [{q['difficulty']}] {q['question']}" for q in questions] + [CUSTOM]
    choice = st.selectbox("Chọn câu hỏi", labels)
    preset = questions[labels.index(choice)] if choice != CUSTOM else None
    question = st.text_area("Câu hỏi", value=preset["question"] if preset else "", height=80)
    evidence = st.text_input("Ghi chú nghiệp vụ (không bắt buộc)", value=preset["evidence"] if preset else "")
    gold_sql = (preset or {}).get("SQL") or ""
    if preset and (question.strip() != preset["question"].strip() or evidence.strip() != preset["evidence"].strip()):
        gold_sql = ""  # the question was edited, the stored answer no longer applies

    inputs = (mode, question, evidence, model, effort, tuple(methods), checklist, ask)
    if st.session_state.get("outcome_inputs") != inputs:
        st.session_state.pop("outcomes", None)
        st.session_state.pop("clarified_with", None)

    if mode == MODE_REPLAY:
        show_replay(db_path, preset)

    if mode == MODE_REFERENCE:
        st.info("Chế độ này chạy SQL tham chiếu có sẵn để xem dữ liệu; không gọi hoặc mô phỏng kết quả model.")
        if gold_sql:
            st.code(gold_sql, language="sql")
            reference = execute(db_path, gold_sql, 30, max_rows=200)
            if reference.ok:
                show_rows(reference.rows, reference.columns)
            else:
                st.error(reference.error)
        elif preset and preset.get("difficulty") == "an toàn":
            blocked = execute(db_path, "DELETE FROM orders", 5)
            st.code("DELETE FROM orders", language="sql")
            st.warning("Lệnh DELETE bị chặn bởi lớp bảo vệ chỉ đọc." if blocked.error_type == "blocked" else "Cần kiểm tra lại lớp bảo vệ.")
        else:
            st.caption("Không có đáp án tham chiếu cho đầu vào này. Chọn Chạy model trực tiếp để hỏi model.")

    def run_all(note: str, reference_sql: str) -> None:
        example = make_example(db_path, schema, question, note, reference_sql)
        with st.spinner("Đang hỏi model…"), ThreadPoolExecutor(max_workers=len(methods)) as pool:
            outcomes = list(pool.map(lambda m: run_method(m, example, model, effort, checklist), methods))
        st.session_state["outcomes"] = (outcomes, bool(reference_sql), reference_sql)
        st.session_state["outcome_inputs"] = inputs

    if mode == MODE_LIVE and st.button("Chạy", type="primary", disabled=not (question.strip() and methods)):
        st.session_state.pop("pending_clarification", None)
        pending = ask_clarification(schema, question, evidence, model, effort) if ask else None
        if pending and pending.get("ambiguous"):
            st.session_state["pending_clarification"] = (inputs, pending)
        else:
            if pending and pending.get("error"):
                st.caption(f"Bước hỏi lại lỗi ({pending['error']}); chạy với câu hỏi như đã nhập.")
            run_all(evidence, gold_sql)

    stored = st.session_state.get("pending_clarification")
    if mode == MODE_LIVE and stored and stored[0] == inputs:
        pending = stored[1]
        st.warning(f"🤔 Model hỏi lại trước khi viết SQL: {pending['question']}")
        keep = "Giữ nguyên câu hỏi, để model tự hiểu"
        answer = st.radio("Chọn cách hiểu", pending["options"] + [keep], key="clarification_choice")
        if st.button("Tiếp tục với lựa chọn này"):
            st.session_state.pop("pending_clarification", None)
            if answer == keep:
                run_all(evidence, gold_sql)
            else:  # the note changed, so the stored reference answer no longer applies
                run_all(with_answer(evidence, answer), "")
                st.session_state["clarified_with"] = answer
    if "outcomes" in st.session_state and st.session_state.get("clarified_with"):
        st.caption(f"Đã thêm vào ghi chú nghiệp vụ: {st.session_state['clarified_with']}")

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
