#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m venv video_engine/.venv
video_engine/.venv/bin/python -m pip install --upgrade pip
video_engine/.venv/bin/python -m pip install fastapi 'uvicorn[standard]' pydantic python-dotenv psutil
video_engine/.venv/bin/python -m video_engine.worker
