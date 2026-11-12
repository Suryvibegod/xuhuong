@echo off
cd /d "%~dp0"
uv run --locked --extra app streamlit run app/streamlit_app.py --server.address 127.0.0.1 --server.headless true --browser.gatherUsageStats false
if errorlevel 1 pause
