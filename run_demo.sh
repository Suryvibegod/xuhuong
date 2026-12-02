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
    # Only versions that every locked package ships wheels for (3.11 to 3.14); newest stable first.
    for candidate in python3.13 python3.12 python3.14 python3.11 python3 python; do
        if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys; sys.exit(not (3, 11) <= sys.version_info[:2] <= (3, 14))'; then
            BASE=$candidate
            break
        fi
    done
    if [ -z "$BASE" ]; then
        echo "Cần Python 3.11 đến 3.14, hoặc uv. Cài uv: https://docs.astral.sh/uv/getting-started/installation/"
        exit 1
    fi
    echo "Dùng Python: $(command -v "$BASE") ($("$BASE" --version 2>&1))"
    VER=$("$BASE" -c 'import sys; print("py%d%d" % sys.version_info[:2])')
    ENV=.venv-demo/$VER
    if [ ! -x "$ENV/bin/python" ]; then
        "$BASE" -m venv "$ENV" || { echo "Không tạo được venv (Debian/Ubuntu: sudo apt install python3-venv)"; exit 1; }
    fi
    PY=$ENV/bin/python
    if ! cmp -s requirements-demo.txt "$ENV/installed.txt"; then
        echo "Đang cài thư viện demo (lần đầu mất vài phút)..."
        "$PY" -m pip install --disable-pip-version-check -q --only-binary=:all: -r requirements-demo.txt
        cp requirements-demo.txt "$ENV/installed.txt"
    fi
fi
if [ "$1" = "--check" ]; then
    exec "$PY" scripts/preflight_demo.py --no-api --serve
fi
# Streamlit asks for an e-mail on its first interactive start; an empty credentials file skips that prompt.
mkdir -p "$HOME/.streamlit"
[ -f "$HOME/.streamlit/credentials.toml" ] || printf '[general]\nemail = ""\n' > "$HOME/.streamlit/credentials.toml"
exec "$PY" -m streamlit run app/streamlit_app.py --server.address 127.0.0.1 --server.headless false --browser.gatherUsageStats false --global.developmentMode false
