@echo off
setlocal
cd /d "%~dp0"
where ffmpeg >nul 2>&1 || (echo Install FFmpeg and add its bin directory to PATH. & exit /b 1)
where ffprobe >nul 2>&1 || (echo FFprobe must be on PATH. & exit /b 1)
if not exist .venv-coaster\Scripts\python.exe py -3.12 -m venv .venv-coaster
if not exist .venv-coaster\Scripts\python.exe exit /b 1
set "PY=.venv-coaster\Scripts\python.exe"
"%PY%" -m pip install -r requirements-coaster.txt || exit /b 1
"%PY%" -m playwright install chromium || exit /b 1
"%PY%" studio.py doctor || exit /b 1
"%PY%" studio.py verify || exit /b 1
"%PY%" studio.py cast
