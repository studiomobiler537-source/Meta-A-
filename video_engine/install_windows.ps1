$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Venv = Join-Path $PSScriptRoot ".venv"
Write-Host "Instalando a base do FRAME STUDIO Engine..."
if (-not (Get-Command py -ErrorAction SilentlyContinue)) { throw "Python 3.11+ não encontrado. Instale Python e marque Add Python to PATH." }
py -3 -m venv $Venv
$Python = Join-Path $Venv "Scripts\python.exe"
& $Python -m pip install --upgrade pip
& $Python -m pip install -r (Join-Path $Root "requirements.txt")
$EnvFile = Join-Path $PSScriptRoot ".env"
if (-not (Test-Path $EnvFile)) {
  $Token = & $Python -c "import secrets; print(secrets.token_urlsafe(36))"
  @"
FRAME_API_TOKEN=$Token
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
FRAME_COMFY_INPUT_DIR=
FRAME_COMFY_FPS=16
FRAME_COMFY_WIDTH=832
FRAME_COMFY_HEIGHT=480
FRAME_COMFY_TIMEOUT=7200
"@ | Set-Content -Encoding UTF8 $EnvFile
  Write-Host "Token local criado em video_engine/.env. Copie-o para as configurações do app; não compartilhe esse arquivo."
}
Write-Host "Dependências instaladas. Modelo de vídeo e CUDA não foram instalados porque precisam corresponder à GPU real."
Write-Host "Inicie ComfyUI, depois video_engine\run_windows.bat e a API em outro terminal."
