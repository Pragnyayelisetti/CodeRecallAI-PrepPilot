@echo off
setlocal
cd /d "%~dp0"
if not exist "backend\.venv\Scripts\python.exe" (
  echo Place this file beside start.py and run Start-CodeRecall.cmd once first.
  pause
  exit /b 1
)
"backend\.venv\Scripts\python.exe" "backend\check_email.py"
set "status=%ERRORLEVEL%"
pause
exit /b %status%
