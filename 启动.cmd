@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "BILIPY=%~dp0runtime\python\python.exe"
if not exist "%BILIPY%" set "BILIPY=%~dp0runtime\venv\Scripts\python.exe"
if not exist "%BILIPY%" (
  echo Run py -3.12 setup_runtime.py first.
  pause
  exit /b 1
)
"%BILIPY%" -E -s -B -X utf8 app.py
if errorlevel 1 pause
