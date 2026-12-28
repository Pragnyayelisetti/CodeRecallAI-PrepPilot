@echo off
setlocal
cd /d "%~dp0"
docker info >nul 2>&1
if errorlevel 1 (
    echo Start Docker Desktop with Linux containers, then run this file again.
    pause
    exit /b 1
)
docker image inspect coderecall-runner:adaptive >nul 2>&1
if errorlevel 1 (
    docker build -t coderecall-runner:adaptive -f backend/Dockerfile.runner backend
    if errorlevel 1 (
        echo Runner build failed. Check Docker and internet access.
        pause
        exit /b 1
    )
)
set "RUNNER_IMAGE=coderecall-runner:adaptive"
call Start-CodeRecall.cmd
