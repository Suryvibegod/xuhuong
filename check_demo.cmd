@echo off
cd /d "%~dp0"
call scripts\pick_python.cmd || (pause & exit /b 1)
set PYTHONUTF8=1
"%PY%" scripts/preflight_demo.py %*
pause
