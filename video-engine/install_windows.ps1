$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Venv = Join-Path $PSScriptRoot ".venv"
Write-Host "Preparando o FRAME STUDIO Engine..."
if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
  throw "Python 3.11+ não encontrado. Instale Python e marque 'Add Python to PATH'."
}
py -3 -m venv $Venv
$Python = Join-Path $Venv "Scripts\python.exe"
& $Python -m pip install --upgrade pip
& $Python -m pip install fastapi "uvicorn[standard]" pydantic python-dotenv psutil
Write-Host "Instalação base concluída. Nenhum modelo de vídeo ou pacote CUDA foi baixado."
Write-Host "Para iniciar: video-engine\run_windows.bat"
