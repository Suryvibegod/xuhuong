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
METHOD_ICONS = {"fixed": "✍️", "refine": "🔁", "agent": "🧭"}

# Page styling. Decoration goes through st.markdown; st.html is kept for result tables only.
CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&display=swap');
.stApp :is(p, label, li, h1, h2, h3, h4, input, textarea, button, [data-baseweb="select"] div, .hero, .hero *, .mhead, .mnote, .summary span, .stats div, .sec, .side-brand, .side-sec, .safe, .hint) { font-family: 'Be Vietnam Pro', 'Segoe UI', sans-serif; }
.block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1500px; }
#MainMenu, footer, [data-testid="stDecoration"] { display: none; }
.hero { background: linear-gradient(120deg, #0B4F5C 0%, #0B7A75 55%, #2BA59B 100%); color: #fff;
        border-radius: 18px; padding: 26px 30px 22px; margin-bottom: 18px; box-shadow: 0 8px 24px rgba(11,79,92,.18); }
.hero .kicker { font-size: .8rem; letter-spacing: .12em; text-transform: uppercase; opacity: .8; font-weight: 600; }
.hero h1 { color: #fff; font-size: 2.1rem; font-weight: 700; margin: 4px 0 6px; padding: 0; }
.hero p { margin: 0 0 14px; opacity: .92; font-size: 1.02rem; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; }
.chips span { background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.28); border-radius: 999px;
              padding: 4px 12px; font-size: .88rem; white-space: nowrap; }
[data-testid="stRadio"] div[role="radiogroup"] { gap: 8px; flex-wrap: wrap; }
[data-testid="stRadio"] div[role="radiogroup"] label { background: #fff; border: 1.5px solid #CFE0E0; border-radius: 999px;
                                 padding: 6px 14px 6px 10px; margin: 0; transition: all .15s; }
[data-testid="stRadio"] div[role="radiogroup"] label:hover { border-color: #0B7A75; }
[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) { background: #0B7A75; border-color: #0B7A75; }
[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) p { color: #fff; font-weight: 600; }
.sec { font-weight: 700; color: #0B4F5C; font-size: 1.05rem; margin: 2px 0 6px; }
.sec .num { display: inline-block; background: #0B7A75; color: #fff; border-radius: 50%; width: 1.5em; height: 1.5em;
            line-height: 1.5em; text-align: center; font-size: .85em; margin-right: 8px; }
[data-testid="stVerticalBlockBorderWrapper"] { background: #fff; border-radius: 16px !important; }
.stButton > button[kind="primary"] p { font-size: 1.1rem; font-weight: 700; }
.stButton > button[kind="primary"] { border-radius: 12px; padding: .6rem 1rem;
                                     box-shadow: 0 4px 14px rgba(11,122,117,.28); }
.stButton > button { border-radius: 12px; }
.mhead { display: flex; align-items: center; gap: 10px; font-size: 1.2rem; font-weight: 700; color: #12232B; }
.mhead .ico { font-size: 1.3rem; width: 2.1rem; height: 2.1rem; border-radius: 10px; display: inline-flex;
              align-items: center; justify-content: center; }
.m-fixed .ico { background: #FDF1DE; } .m-refine .ico { background: #E6F0FB; } .m-agent .ico { background: #E3F4F1; }
.mnote { color: #5B6B73; font-size: .88rem; margin: 4px 0 10px; min-height: 2.6em; }
.stats { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin: 12px 0 8px; }
.stats div { background: #EEF5F5; border-radius: 10px; padding: 8px 12px; }
.stats b { display: block; font-size: 1.15rem; color: #0B4F5C; }
.stats small { display: block; color: #5B6B73; font-size: .8rem; }
.summary { display: flex; flex-wrap: wrap; gap: 10px; margin: 6px 0 14px; }
.summary span { background: #fff; border: 1px solid #D5E3E3; border-radius: 12px; padding: 8px 14px; font-size: .95rem; }
.summary b { color: #0B7A75; }
.hint { border: 2px dashed #CFE0E0; border-radius: 16px; padding: 22px; text-align: center; color: #5B6B73; background: #fff; }
[data-testid="stAlert"] { border-radius: 12px; }
[data-testid="stExpander"] details { border-radius: 12px; background: #fff; }
[data-testid="stSidebar"] { background: #fff; border-right: 1px solid #E2ECEC; }
.side-brand { font-size: 1.25rem; font-weight: 700; color: #0B4F5C; margin-bottom: 4px; }
.side-sec { font-size: .74rem; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; color: #7A8B93; margin: 14px 0 4px; }
.safe { background: #E3F4F1; border-radius: 12px; padding: 10px 12px; font-size: .85rem; color: #0B4F5C; margin-top: 10px; }
</style>"""


def md(html: str) -> None:
    st.markdown(html, unsafe_allow_html=True)


def hero(model_name: str, effort: str) -> None:
    md('<div class="hero"><div class="kicker">CO5179 · Text-to-SQL với LLM · Demo</div>'
       '<h1>🔎 Hỏi dữ liệu bằng tiếng Việt</h1>'
       '<p>Chuỗi Điện Máy Sao Việt (dữ liệu giả lập). Ba cách viết SQL chạy song song: '
       'viết một lần, tự sửa lỗi và agent khám phá database.</p>'
       '<div class="chips"><span>🗄️ 9 bảng · 2.400 khách hàng · 14.000 đơn hàng</span>'
       '<span>🔒 Kết nối chỉ đọc, chỉ chấp nhận SELECT</span>'
       f'<span>🤖 {escape(model_name)} · mức {escape(effort)}</span></div></div>')


def section(number: int, title: str) -> None:
    md(f'<div class="sec"><span class="num">{number}</span>{escape(title)}</div>')


def method_head(method: str, checklist: bool) -> None:
    title = "Agent + bảng tự kiểm" if method == "agent" and checklist else METHOD_LABELS[method]
    md(f'<div class="mhead m-{method}"><span class="ico">{METHOD_ICONS[method]}</span>{escape(title)}</div>'
       f'<div class="mnote">{escape(METHOD_NOTES[method])}</div>')


def stats(items: list[tuple[str, str]]) -> None:
    md('<div class="stats">' + "".join(f"<div><b>{escape(v)}</b><small>{escape(k)}</small></div>" for k, v in items) + "</div>")


def show_rows(rows, columns):
    """Escaped table; avoids optional Arrow native DLLs for small demo results."""
    headers = "".join(f"<th>{escape(str(c))}</th>" for c in columns)
    body = "".join("<tr>" + "".join(f"<td>{escape('NULL' if v is None else str(v))}</td>" for v in row) + "</tr>" for row in rows)
    st.html('<div style="overflow:auto;max-height:420px;border:1px solid #D5E3E3;border-radius:12px">'
            '<table style="border-collapse:collapse;width:100%;font-size:14px">'
            '<style>th,td{padding:7px 12px;text-align:left;border-bottom:1px solid #E6EEEE}'
            'th{background:#E3F4F1;color:#0B4F5C;font-weight:600;position:sticky;top:0}'
            'tbody tr:nth-child(even){background:#F7FAFA}tbody tr:last-child td{border-bottom:none}</style>'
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
    method_head(out["method"], bool(out.get("checklist")))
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
    st.code(result.sql or "(không có SQL)", language="sql", wrap_lines=True)
    if run is not None and run.ok:
        show_rows(run.rows[:200], run.columns)
    elif run is not None and run.error_type != "blocked":
        st.warning(run.error)
    cost = f"${out['cost']:.4f}" if out["cost"] is not None else "—"
    stats([("lượt gọi model", str(result.usage.calls)), ("lượt chạy SQL", str(result.sql_executions)),
           ("chi phí ước tính", cost), ("thời gian", f"{out['seconds']:.0f} giây")])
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
        with column, st.container(border=True):
            method_head(check["method"], bool(check.get("checklist")))
            if not check.get("api_ok"):
                st.error(f"Lần ghi này gọi model thất bại: {check.get('error_type')}")
                continue
            label, note = RECORDED_TEXT.get(check.get("outcome"), ("•", check.get("outcome", "")))
            (st.success if check.get("outcome") == "correct" else st.error if label.startswith(("❌", "⛔")) else st.info)(f"{label} — {note}")
            st.code(check.get("sql") or "(không có SQL)", language="sql", wrap_lines=True)
            if check.get("sql"):
                run = execute(db_path, check["sql"], 30, max_rows=200)
                if run.ok:
                    show_rows(run.rows[:200], run.columns)
                elif run.error_type != "blocked":
                    st.warning(run.error)
            stats([("lượt gọi model", str(check.get("calls", 0)))])


def summary_bar(outcomes: list[dict], has_gold: bool) -> None:
    done = [o for o in outcomes if "error" not in o]
    parts = []
    if has_gold:
        right = sum(1 for o in done if "verdict" in o and o["verdict"].ex)
        parts.append(f"✅ <b>{right}/{len(outcomes)}</b> phương pháp đúng")
    costs = [o["cost"] for o in done if o.get("cost") is not None]
    if costs:
        parts.append(f"💵 Tổng chi phí <b>${sum(costs):.4f}</b>")
    if done:
        parts.append(f"⏱️ Lâu nhất <b>{max(o['seconds'] for o in done):.0f} giây</b>")
        parts.append(f"🔁 Tổng <b>{sum(o['result'].usage.calls for o in done)}</b> lượt gọi model")
    if parts:
        md('<div class="summary">' + "".join(f"<span>{p}</span>" for p in parts) + "</div>")


def main() -> None:
    st.set_page_config(page_title="Hỏi dữ liệu bằng tiếng Việt", page_icon="🔎", layout="wide")
    md(CSS)
    load_env()
    db_path, schema = retail_database()
    questions = preset_questions()

    with st.sidebar:
        md('<div class="side-brand">⚙️ Thiết lập</div>')
        md('<div class="side-sec">Mô hình</div>')
        model_name = st.selectbox("Model", list(MODELS), index=list(MODELS.values()).index(RECOMMENDED["model"]))
        model = MODELS[model_name]
        effort = st.select_slider("Mức suy luận", ["minimal", "low", "medium", "high"], value=RECOMMENDED["reasoning_effort"])
        md('<div class="side-sec">Phương pháp</div>')
        methods = [m for m in METHOD_LABELS if st.checkbox(f"{METHOD_ICONS[m]} {METHOD_LABELS[m]}", value=True, help=METHOD_NOTES[m])]
        checklist = st.checkbox("Bảng tự kiểm cho Agent", value=RECOMMENDED["checklist"])
        md('<div class="side-sec">Tuỳ chọn</div>')
        ask = st.checkbox("Cho model hỏi lại khi câu hỏi mơ hồ", value=False,
                          help="Một lượt gọi model trước khi chạy: nếu câu hỏi có nhiều cách hiểu, model hỏi lại và lựa chọn của bạn được thêm vào ghi chú nghiệp vụ.")
        md('<div class="safe">🔒 Mọi câu lệnh đều chạy trên kết nối chỉ đọc, có giới hạn thời gian và chỉ chấp nhận SELECT.</div>')

    hero(model_name, effort)
    mode = st.radio("Chế độ", [MODE_REFERENCE, MODE_LIVE, MODE_REPLAY], horizontal=True)

    labels = [f"{q['question_id']}. [{q['difficulty']}] {q['question']}" for q in questions] + [CUSTOM]
    with st.container(border=True):
        section(1, "Câu hỏi")
        choice = st.selectbox("Chọn câu hỏi", labels)
        preset = questions[labels.index(choice)] if choice != CUSTOM else None
        left, right = st.columns([3, 2])
        question = left.text_area("Câu hỏi", value=preset["question"] if preset else "", height=80)
        evidence = right.text_input("Ghi chú nghiệp vụ (không bắt buộc)", value=preset["evidence"] if preset else "")
    gold_sql = (preset or {}).get("SQL") or ""
    if preset and (question.strip() != preset["question"].strip() or evidence.strip() != preset["evidence"].strip()):
        gold_sql = ""  # the question was edited, the stored answer no longer applies

    inputs = (mode, question, evidence, model, effort, tuple(methods), checklist, ask)
    if st.session_state.get("outcome_inputs") != inputs:
        st.session_state.pop("outcomes", None)
        st.session_state.pop("clarified_with", None)

    if mode == MODE_REPLAY:
        section(2, "Bản ghi lần gọi Meta")
        show_replay(db_path, preset)

    if mode == MODE_REFERENCE:
        with st.container(border=True):
            section(2, "Đáp án tham chiếu")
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
        with st.spinner(f"Đang hỏi {model_name}… các phương pháp chạy song song"), ThreadPoolExecutor(max_workers=len(methods)) as pool:
            outcomes = list(pool.map(lambda m: run_method(m, example, model, effort, checklist), methods))
        st.session_state["outcomes"] = (outcomes, bool(reference_sql), reference_sql)
        st.session_state["outcome_inputs"] = inputs

    if mode == MODE_LIVE and st.button("Chạy", type="primary", disabled=not (question.strip() and methods), use_container_width=True):
        st.session_state.pop("pending_clarification", None)
        pending = ask_clarification(schema, question, evidence, model, effort) if ask else None
        if pending and pending.get("ambiguous"):
            st.session_state["pending_clarification"] = (inputs, pending)
        else:
            if pending and pending.get("error"):
                st.caption(f"Bước hỏi lại lỗi ({pending['error']}); chạy với câu hỏi như đã nhập.")
            run_all(evidence, gold_sql)

    stored = st.session_state.get("pending_clarification")
    waiting = mode == MODE_LIVE and stored and stored[0] == inputs
    if waiting:
        pending = stored[1]
        with st.container(border=True):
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
        section(2, "Kết quả của từng phương pháp")
        summary_bar(outcomes, has_gold)
        for column, out in zip(st.columns(len(outcomes)), outcomes):
            with column, st.container(border=True):
                show_outcome(out, has_gold)
        if has_gold:
            with st.expander("Đáp án tham chiếu"):
                st.code(shown_gold, language="sql")
    elif mode == MODE_LIVE and not waiting:
        md('<div class="hint">Bấm <b>Chạy</b> để các phương pháp cùng trả lời câu hỏi. '
           'Mỗi cột cho biết đúng hay sai, câu SQL, kết quả, chi phí và thời gian.</div>')

    st.write("")
    with st.expander("Cấu trúc database gửi cho model"):
        st.code(schema, language="sql")


main()
