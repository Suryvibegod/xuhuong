"""Kiểm tra nhanh trước giờ demo: thư viện, database, lớp chỉ đọc, bản ghi phát lại, API key, một lần gọi Meta và một lần gọi Claude (nếu có key).

    check_demo.cmd                 (Windows, tự chọn Python chạy được)
    python scripts/preflight_demo.py [--no-api]

Không in API key. Lần gọi Meta là một câu "Reply with OK", chi phí không đáng kể.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "demo"))
results: list[tuple[bool, str]] = []


def check(ok: bool, text: str) -> bool:
    results.append((ok, text))
    print(("[ OK ] " if ok else "[LỖI] ") + text, flush=True)
    return ok


def serve_check() -> None:
    """Start the real Streamlit server on a free local port, wait for it to answer, then stop it."""
    import socket
    import subprocess
    import urllib.request

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    command = [sys.executable, "-m", "streamlit", "run", str(ROOT / "app/streamlit_app.py"), "--server.address", "127.0.0.1",
               "--server.port", str(port), "--server.headless", "true", "--browser.gatherUsageStats", "false",
               "--global.developmentMode", "false"]
    server = subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    ok, detail = False, "không trả lời trong 90 giây"
    try:
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline and server.poll() is None:
            try:
                health = urllib.request.urlopen(f"http://127.0.0.1:{port}/_stcore/health", timeout=3).read()
                page = urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=10).status
                ok, detail = health == b"ok" and page == 200, f"health={health.decode()} page={page}"
                break
            except OSError:
                time.sleep(1)
        if server.poll() is not None:
            detail = "tiến trình dừng: " + server.stdout.read().decode("utf-8", "replace")[-400:]
    finally:
        server.terminate()
        try:
            server.wait(10)
        except subprocess.TimeoutExpired:
            server.kill()
    check(ok, f"Web demo khởi động được ({detail})")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-api", action="store_true", help="bỏ qua lần gọi Meta thật")
    parser.add_argument("--serve", action="store_true", help="khởi động web demo trên cổng trống rồi tắt")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    try:
        import openai  # noqa: F401
        import streamlit  # noqa: F401
        import build_retail_db
        from t2s.config import RunConfig, api_settings, load_env
        from t2s.db import execute
        from t2s.llm import LLM
    except Exception as e:
        check(False, f"Thiếu thư viện: {type(e).__name__}: {e}")
        return 1
    check(True, f"Python {sys.version.split()[0]} và thư viện demo")

    db = build_retail_db.DB_PATH
    if not db.exists():
        build_retail_db.build(db)
    questions = [json.loads(s) for s in (ROOT / "demo/questions_vi.jsonl").read_text(encoding="utf-8").splitlines() if s]
    bad = [q["question_id"] for q in questions if q["SQL"] and not execute(db, q["SQL"], 30).ok]
    check(not bad, f"Database demo và {sum(1 for q in questions if q['SQL'])} SQL tham chiếu" + (f" (lỗi: {bad})" if bad else ""))
    check(execute(db, "DELETE FROM orders", 5).error_type == "blocked", "Lớp chỉ đọc chặn DELETE")

    recording = ROOT / "verification/live-meta-low-20261114.json"
    try:
        checks = json.loads(recording.read_text(encoding="utf-8"))["checks"]
        check({c["question_id"] for c in checks} == {9, 11, 15}, "Bản ghi cho chế độ phát lại (câu 9, 11, 15)")
    except Exception as e:
        check(False, f"Không đọc được bản ghi phát lại: {e}")

    project = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))["recommended"]
    load_env()
    cfg = RunConfig(model=project["model"], reasoning_effort=project["reasoning_effort"])
    try:
        key, url = api_settings(cfg)
        check(True, "Đã có META_API_KEY trong environment (không in giá trị)")
    except RuntimeError:
        key = None
        if args.no_api:  # offline check: replay and reference modes still work
            print("[CHÚ Ý] Chưa có META_API_KEY: chỉ dùng được chế độ xem mẫu và phát lại", flush=True)
        else:
            check(False, "Chưa có META_API_KEY: chế độ gọi trực tiếp sẽ báo lỗi; vẫn dùng được chế độ phát lại")
    if key and not args.no_api:
        start = time.monotonic()
        try:
            LLM(key, url, cfg.model, cfg.reasoning_effort, 200, None, max_retries=1, request_timeout_s=60).chat(
                [{"role": "user", "content": "Reply with OK"}])
            check(True, f"Gọi được Meta ({cfg.model}, {cfg.reasoning_effort}) trong {time.monotonic() - start:.1f} giây")
        except Exception as e:
            check(False, f"Không gọi được Meta: {type(e).__name__}: {str(e)[:160]}. Dùng chế độ phát lại khi demo.")

    # Claude Sonnet 5.5 is optional in the demo: a missing key is a note, not a failure.
    import os
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("[CHÚ Ý] Chưa có ANTHROPIC_API_KEY: demo vẫn chạy với Meta, chỉ không chọn được Claude Sonnet 5.5", flush=True)
    elif args.no_api:
        check(True, "Đã có ANTHROPIC_API_KEY (không in giá trị)")
    else:
        start = time.monotonic()
        try:
            from t2s.llm import AnthropicLLM
            AnthropicLLM(os.environ["ANTHROPIC_API_KEY"], "claude-sonnet-5-5", "low", 200, max_retries=1,
                         request_timeout_s=60).chat([{"role": "user", "content": "Reply with OK"}])
            check(True, f"Gọi được Claude Sonnet 5.5 trong {time.monotonic() - start:.1f} giây")
        except Exception as e:
            check(False, f"Không gọi được Claude: {type(e).__name__}: {str(e)[:160]}. Khi demo bỏ bước chạy Claude.")

    if args.serve:
        serve_check()

    failed = [t for ok, t in results if not ok]
    print()
    print("SẴN SÀNG DEMO" if not failed else f"CÓ {len(failed)} MỤC CẦN XỬ LÝ")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
