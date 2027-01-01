@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (python start.py --setup-compiler) else (py -3 start.py --setup-compiler)
pause
