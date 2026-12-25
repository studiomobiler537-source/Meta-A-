#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -c 'import sys; assert sys.version_info >= (3, 11), "Python 3.11+ é obrigatório"'
python3 -m venv video_engine/.venv
video_engine/.venv/bin/python -m pip install --upgrade pip
video_engine/.venv/bin/python -m pip install -r requirements.txt
if [[ ! -f video_engine/.env ]]; then
  TOKEN="$(video_engine/.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(36))')"
  cat > video_engine/.env <<EOF
FRAME_API_TOKEN=$TOKEN
ALLOWED_ORIGINS=https://studiomobiler537-source.github.io,http://localhost:8000,http://127.0.0.1:8000
FRAME_ENGINE_DATA=video_engine/data
FRAME_VIDEO_PROVIDER=unconfigured
FRAME_COMFY_URL=http://127.0.0.1:8188
FRAME_COMFY_WORKFLOW=video_engine/workflows/video_api.json
FRAME_COMFY_PROMPT_NODE=
FRAME_COMFY_PROMPT_INPUT=text
FRAME_COMFY_IMAGE_NODE=
FRAME_COMFY_IMAGE_INPUT=image
FRAME_COMFY_VIDEO_NODE=
FRAME_COMFY_VIDEO_INPUT=file
FRAME_COMFY_INPUT_DIR=
FRAME_COMFY_FPS=16
FRAME_COMFY_WIDTH=832
FRAME_COMFY_HEIGHT=480
FRAME_COMFY_TIMEOUT=7200
EOF
  echo "Token local salvo em video_engine/.env. Copie-o para as configurações do app e mantenha-o privado."
fi
exec video_engine/.venv/bin/python -m video_engine.worker
