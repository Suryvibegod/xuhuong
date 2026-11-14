@echo off
rem Sets PY to a Python that can run the demo. Called by run_demo.cmd and check_demo.cmd.
rem 1. uv installed: locked environment in .venv. Some Windows machines (Smart App Control / WDAC)
rem    block the python.exe copied into .venv; then the venv's base interpreter is used with the
rem    venv's packages on PYTHONPATH.
rem 2. No uv (or DEMO_NO_UV=1): Python 3.11+ from the py launcher or PATH, packages from
rem    requirements-demo.txt (exported from uv.lock, with hashes) in %LOCALAPPDATA%\co5179-demo.
if defined DEMO_NO_UV goto :nouv
where uv >nul 2>&1 || goto :nouv
uv sync --locked --extra app --inexact >nul 2>&1
if errorlevel 1 (echo Khong cai duoc thu vien bang uv. Kiem tra mang. & exit /b 1)
".venv\Scripts\python.exe" -c "pass" >nul 2>&1
if not errorlevel 1 (set "PY=.venv\Scripts\python.exe" & exit /b 0)
set "VENV_HOME="
for /f "tokens=1,* delims==" %%A in ('findstr /b /c:"home" ".venv\pyvenv.cfg"') do set "VENV_HOME=%%B"
if not defined VENV_HOME (echo Khong doc duoc .venv\pyvenv.cfg & exit /b 1)
for /f "tokens=* delims= " %%H in ("%VENV_HOME%") do set "VENV_HOME=%%H"
"%VENV_HOME%\python.exe" -c "pass" >nul 2>&1
if errorlevel 1 (echo Windows chan ca Python goc: %VENV_HOME% & exit /b 1)
echo Windows chan Python trong .venv; dung Python goc cua uv: %VENV_HOME%
set "PY=%VENV_HOME%\python.exe"
set "PYTHONPATH=%CD%\.venv\Lib\site-packages"
exit /b 0

:nouv
rem Only versions that every locked package ships wheels for (3.11 to 3.14); newest stable first.
set "PY="
for %%V in (3.13 3.12 3.14 3.11) do if not defined PY (
    py -%%V -c "pass" >nul 2>&1 && for /f "delims=" %%P in ('py -%%V -c "import sys; print(sys.executable)"') do set "PY=%%P"
)
if defined PY goto :havepy
python -c "import sys; raise SystemExit(not (3, 11) <= sys.version_info[:2] <= (3, 14))" >nul 2>&1
if not errorlevel 1 for /f "delims=" %%P in ('python -c "import sys; print(sys.executable)"') do set "PY=%%P"
if defined PY goto :havepy
echo Can Python 3.11 den 3.14, hoac uv. Cai uv: https://docs.astral.sh/uv/getting-started/installation/
exit /b 1

:havepy
echo Dung Python: %PY%
"%PY%" -c "import sys; print('py%%d%%d' %% sys.version_info[:2])" > "%TEMP%\co5179_pyver.txt"
set /p PYVER=<"%TEMP%\co5179_pyver.txt"
rem Preferred: an isolated venv. If App Control blocks its python.exe, install into a folder instead.
rem Outside the repo: a short path avoids the 260-character limit that pip hits on Windows.
set "ENVDIR=%LOCALAPPDATA%\co5179-demo\%PYVER%"
if not exist "%ENVDIR%\Scripts\python.exe" "%PY%" -m venv "%ENVDIR%" >nul 2>&1
"%ENVDIR%\Scripts\python.exe" -c "pass" >nul 2>&1
if errorlevel 1 goto :target
set "PY=%ENVDIR%\Scripts\python.exe"
fc /b requirements-demo.txt "%ENVDIR%\installed.txt" >nul 2>&1
if not errorlevel 1 exit /b 0
echo Dang cai thu vien demo vao %ENVDIR% (lan dau mat vai phut)...
"%PY%" -m pip install --disable-pip-version-check -q --only-binary=:all: -r requirements-demo.txt
if errorlevel 1 (echo pip khong cai duoc thu vien. Kiem tra mang hoac cai uv. & exit /b 1)
copy /y requirements-demo.txt "%ENVDIR%\installed.txt" >nul
exit /b 0

:target
set "PKG=%LOCALAPPDATA%\co5179-demo\packages-%PYVER%"
set "PYTHONPATH=%PKG%"
fc /b requirements-demo.txt "%PKG%\installed.txt" >nul 2>&1
if not errorlevel 1 exit /b 0
echo Windows chan venv; cai thu vien demo vao %PKG% (lan dau mat vai phut)...
"%PY%" -m pip install --disable-pip-version-check -q --only-binary=:all: --upgrade --target "%PKG%" -r requirements-demo.txt 2>nul
"%PY%" -c "import streamlit, openai, pandas" >nul 2>&1
if errorlevel 1 (echo pip khong cai duoc thu vien. Kiem tra mang hoac cai uv. & exit /b 1)
copy /y requirements-demo.txt "%PKG%\installed.txt" >nul
exit /b 0
