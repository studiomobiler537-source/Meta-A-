@echo off
cd /d "%~dp0\.."
if not exist "video_engine\.venv\Scripts\python.exe" (
  echo Execute video_engine\install_windows.ps1 primeiro.
  pause
  exit /b 1
)
"video_engine\.venv\Scripts\python.exe" -m video_engine.worker
