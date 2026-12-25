"""Run as a separate long-lived process; closing the browser does not stop it."""
from __future__ import annotations
import logging, os, signal, time
from pathlib import Path
from .config import OUTPUT_DIR, POLL_SECONDS
from .engine import claim_next, recover_interrupted, update_job
from .hardware import inspect_hardware
from .providers.unconfigured import UnconfiguredProvider

logging.basicConfig(level=os.getenv("FRAME_ENGINE_LOG_LEVEL","INFO"),
                    format="%(asctime)s %(levelname)s %(message)s")
log=logging.getLogger("frame-engine")
STOP=False

def stop(*_):
    global STOP
    STOP=True

def main():
    signal.signal(signal.SIGINT,stop)
    if hasattr(signal,"SIGTERM"): signal.signal(signal.SIGTERM,stop)
    recovered=recover_interrupted()
    log.info("FRAME engine iniciado; tarefas recuperadas=%s; hardware=%s", recovered, inspect_hardware())
    provider=UnconfiguredProvider()
    while not STOP:
        job=claim_next()
        if not job:
            time.sleep(POLL_SECONDS)
            continue
        job_id=job["job_id"]
        try:
            update_job(job_id,status="generating",stage="Verificando motor",progress=1,
                       message="Verificando GPU, dependências e modelo.")
            hw=inspect_hardware()
            if not hw["cuda_available"]:
                raise RuntimeError("CUDA não está disponível. Confira GPU NVIDIA, driver e instalação compatível do PyTorch.")
            output=provider.generate(job, lambda pct,stage,msg: update_job(
                job_id,status="generating",progress=max(1,min(99,float(pct))),stage=stage,message=msg))
            path=Path(output).resolve()
            if not path.is_file() or path.suffix.lower()!=".mp4":
                raise RuntimeError("O provedor não retornou um arquivo MP4 real.")
            update_job(job_id,status="completed",progress=100,stage="Concluído",
                       message="Vídeo renderizado e validado.",output_path=str(path))
        except Exception as exc:
            # Keep failed jobs visible; a later retry can be explicitly requested by the UI.
            update_job(job_id,status="failed",stage="Falha",message=str(exc),error=str(exc))
            log.exception("Falha na tarefa %s",job_id)
    log.info("FRAME engine encerrado.")

if __name__=="__main__":
    main()
