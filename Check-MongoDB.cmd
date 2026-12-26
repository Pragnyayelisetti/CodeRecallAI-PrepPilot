@echo off
setlocal
cd /d "%~dp0"
if not exist "backend\.venv\Scripts\python.exe" (
  echo Run Start-CodeRecall.cmd once to install the packages first.
  pause
  exit /b 1
)
"backend\.venv\Scripts\python.exe" "backend\check_mongodb.py"
set "status=%ERRORLEVEL%"
pause
exit /b %status%
