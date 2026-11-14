@echo off
rem Windows: double-click to start the demo. "run_demo.cmd --check" runs the offline readiness check.
cd /d "%~dp0"
call scripts\pick_python.cmd || goto :failed
set PYTHONUTF8=1
if /i not "%~1"=="--check" goto :serve
"%PY%" scripts/preflight_demo.py --no-api --serve
exit /b %errorlevel%
:serve
"%PY%" -m streamlit run app/streamlit_app.py --server.address 127.0.0.1 --server.headless false --browser.gatherUsageStats false --global.developmentMode false
if errorlevel 1 pause
exit /b 0
:failed
if /i not "%~1"=="--check" pause
exit /b 1
