@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (python start.py --check-compilers) else (py -3 start.py --check-compilers)
pause
