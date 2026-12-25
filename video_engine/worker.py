"""Run as a separate long-lived process; closing the browser does not stop it."""
from __future__ import annotations
import json, logging, os, signal, time
from datetime import datetime, timezone
from pathlib import Path
from .config import POLL_SECONDS, HEARTBEAT_PATH
from .engine import claim_next, recover_interrupted, update_job
from .hardware import inspect_hardware
from .providers.unconfigured import UnconfiguredProvider
from .providers.comfyui import ComfyUIProvider

logging.basicConfig(level=os.getenv("FRAME_ENGINE_LOG_LEVEL","INFO"),
                    format="%(asctime)s %(levelname)s %(message)s")
log=logging.getLogger("frame-engine")
STOP=False

def stop(*_):
    global STOP
    STOP=True

def get_provider():
    name=os.getenv("FRAME_VIDEO_PROVIDER","unconfigured").strip().lower()
    if name=="comfyui":
        return ComfyUIProvider()
    if name in ("","unconfigured"):
        return UnconfiguredProvider()
    raise RuntimeError(f"Provedor desconhecido: {name}")

def main():
    signal.signal(signal.SIGINT,stop)
    if hasattr(signal,"SIGTERM"): signal.signal(signal.SIGTERM,stop)
    recovered=recover_interrupted()
    hardware=inspect_hardware()
    log.info("FRAME engine iniciado; tarefas recuperadas=%s; hardware=%s",recovered,hardware)
    try:
        provider=get_provider()
        log.info("Provedor selecionado: %s",os.getenv("FRAME_VIDEO_PROVIDER","unconfigured"))
    except Exception:
        log.exception("Não foi possível iniciar o provedor.")
        return
    while not STOP:
        HEARTBEAT_PATH.write_text(json.dumps({"pid":os.getpid(),"updated_at":datetime.now(timezone.utc).isoformat()}),encoding="utf-8")
        job=claim_next()
        if not job:
            time.sleep(POLL_SECONDS)
            continue
        job_id=job["job_id"]
        try:
            update_job(job_id,status="generating",stage="Preparando modelo",progress=1,
                       message="Preparando o modelo de vídeo local.")
            output=provider.generate(job,lambda pct,stage,msg:update_job(
                job_id,status="generating",progress=max(1,min(99,float(pct))),
                stage=stage,message=msg))
            path=Path(output).resolve()
            if not path.is_file() or path.suffix.lower()!=".mp4" or path.stat().st_size<1024:
                raise RuntimeError("O provedor não retornou um arquivo MP4 válido.")
            update_job(job_id,status="completed",progress=100,stage="Concluído",
                       message="Vídeo renderizado e validado.",output_path=str(path))
        except Exception as exc:
            update_job(job_id,status="failed",stage="Falha",message=str(exc),error=str(exc))
            log.exception("Falha na tarefa %s",job_id)
    log.info("FRAME engine encerrado.")

if __name__=="__main__":
    main()
