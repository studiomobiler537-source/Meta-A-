"""Best-effort diagnostics. Never pretends software can create GPU hardware."""
from __future__ import annotations
import os, platform, shutil, subprocess
from typing import Any

def _run(command: list[str], timeout: int = 8) -> str | None:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
        if result.returncode == 0:
            return result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        pass
    return None

def inspect_hardware() -> dict[str, Any]:
    cpu = platform.processor() or platform.machine() or "Desconhecido"
    try:
        import psutil
        ram_total = round(psutil.virtual_memory().total / (1024**3), 1)
        ram_available = round(psutil.virtual_memory().available / (1024**3), 1)
        cpu_threads = psutil.cpu_count(logical=True)
    except ImportError:
        ram_total = ram_available = None
        cpu_threads = os.cpu_count()
    gpu_text = _run(["nvidia-smi", "--query-gpu=name,memory.total,memory.free,driver_version", "--format=csv,noheader,nounits"])
    gpus = []
    if gpu_text:
        for line in gpu_text.splitlines():
            parts = [p.strip() for p in line.split(",")]
            if len(parts) >= 4:
                gpus.append({"name": parts[0], "vram_total_mb": parts[1], "vram_free_mb": parts[2], "driver": parts[3]})
    cuda_available = False
    torch_version = None
    try:
        import torch
        torch_version = torch.__version__
        cuda_available = bool(torch.cuda.is_available())
        if cuda_available:
            gpus = [{"name": torch.cuda.get_device_name(i),
                     "vram_total_mb": round(torch.cuda.get_device_properties(i).total_memory / 1024**2),
                     "vram_free_mb": None, "driver": "consultar nvidia-smi"} for i in range(torch.cuda.device_count())]
    except ImportError:
        pass
    ffmpeg = shutil.which("ffmpeg")
    ffmpeg_version = None
    if ffmpeg:
        output = _run([ffmpeg, "-version"])
        ffmpeg_version = output.splitlines()[0] if output else "instalado"
    return {
        "os": platform.platform(), "cpu": cpu, "cpu_threads": cpu_threads,
        "ram_total_gb": ram_total, "ram_available_gb": ram_available,
        "nvidia_gpus": gpus, "cuda_available": cuda_available,
        "torch_version": torch_version, "ffmpeg_path": ffmpeg,
        "ffmpeg_version": ffmpeg_version,
        "render_mode": "cuda" if cuda_available else "cpu_or_unavailable",
        "notes": [
            "A GPU é detectada no hardware real; nenhuma GPU é simulada.",
            "CUDA só fica disponível com GPU/driver/PyTorch compatíveis.",
            "Sem modelo de vídeo instalado, o worker não renderiza conteúdo."
        ]
    }
