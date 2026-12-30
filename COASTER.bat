@echo off
setlocal
cd /d "%~dp0"
if not exist .venv-coaster\Scripts\python.exe (echo Run SETUP.bat first. & exit /b 1)
if "%~1"=="" (
  .venv-coaster\Scripts\python.exe studio.py preview
) else (
  .venv-coaster\Scripts\python.exe studio.py %*
)
