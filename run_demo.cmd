@echo off
rem Windows: double-click to start the demo. "run_demo.cmd --check" runs the offline readiness check.
cd /d "%~dp0"
call scripts\pick_python.cmd || goto :failed
set PYTHONUTF8=1
if /i not "%~1"=="--check" goto :serve
"%PY%" scripts/preflight_demo.py --no-api --serve
exit /b %errorlevel%
:serve
rem Streamlit asks for an e-mail on its first interactive start; an empty credentials file skips that prompt.
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
    mkdir "%USERPROFILE%\.streamlit" 2>nul
    (echo [general]& echo email = "")>"%USERPROFILE%\.streamlit\credentials.toml"
)
"%PY%" -m streamlit run app/streamlit_app.py --server.address 127.0.0.1 --server.headless false --browser.gatherUsageStats false --global.developmentMode false
if errorlevel 1 pause
exit /b 0
:failed
if /i not "%~1"=="--check" pause
exit /b 1
