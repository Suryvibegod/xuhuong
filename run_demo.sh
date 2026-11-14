#!/bin/sh
# macOS / Linux: ./run_demo.sh starts the demo; ./run_demo.sh --check runs the offline readiness check.
# Uses uv when installed (locked .venv); otherwise Python 3.11+ with a venv and requirements-demo.txt.
set -e
cd "$(dirname "$0")"
export PYTHONUTF8=1
if [ -z "$DEMO_NO_UV" ] && command -v uv >/dev/null 2>&1; then
    uv sync --locked --extra app --inexact -q
    PY=.venv/bin/python
else
    BASE=""
    for candidate in python3 python; do
        if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
            BASE=$candidate
            break
        fi
    done
    if [ -z "$BASE" ]; then
        echo "Cần Python 3.11 trở lên hoặc uv. Cài uv: https://docs.astral.sh/uv/getting-started/installation/"
        exit 1
    fi
    VER=$("$BASE" -c 'import sys; print("py%d%d" % sys.version_info[:2])')
    ENV=.venv-demo/$VER
    if [ ! -x "$ENV/bin/python" ]; then
        "$BASE" -m venv "$ENV" || { echo "Không tạo được venv (Debian/Ubuntu: sudo apt install python3-venv)"; exit 1; }
    fi
    PY=$ENV/bin/python
    if ! cmp -s requirements-demo.txt "$ENV/installed.txt"; then
        echo "Đang cài thư viện demo (lần đầu mất vài phút)..."
        "$PY" -m pip install --disable-pip-version-check -q -r requirements-demo.txt
        cp requirements-demo.txt "$ENV/installed.txt"
    fi
fi
if [ "$1" = "--check" ]; then
    exec "$PY" scripts/preflight_demo.py --no-api --serve
fi
exec "$PY" -m streamlit run app/streamlit_app.py --server.address 127.0.0.1 --server.headless false --browser.gatherUsageStats false --global.developmentMode false
