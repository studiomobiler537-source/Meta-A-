@echo off
cd /d "%~dp0\.."
if not exist "video-engine\.venv\Scripts\python.exe" (
  echo Execute install_windows.ps1 primeiro.
  pause
  exit /b 1
)
"video-engine\.venv\Scripts\python.exe" -m video_engine.worker
