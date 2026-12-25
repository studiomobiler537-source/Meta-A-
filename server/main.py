import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from video_engine.engine import create_job as enqueue_job, get_job as read_job, list_jobs
from video_engine.hardware import inspect_hardware

app = FastAPI(title="FRAME STUDIO Local Engine API", version="0.2.0")

allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:8000").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=10, max_length=20000)
    duration_seconds: int = Field(default=5, ge=3, le=60)
    aspect_ratio: str = Field(default="16:9", pattern=r"^(16:9|9:16|1:1)$")
    reference_images: list[str] = Field(default_factory=list, max_length=35)

@app.get("/api/health")
async def health():
    return {
        "ok": True,
        "service": "FRAME STUDIO Local Engine API",
        "video_generation": "model_not_configured",
        "message": "A fila persistente está disponível; falta instalar e configurar um modelo real.",
    }

@app.get("/api/engine/health")
async def engine_health():
    hardware = inspect_hardware()
    jobs = list_jobs(100)
    return {
        "ok": True,
        "hardware": hardware,
        "queue": {
            "queued": sum(j["status"] == "queued" for j in jobs),
            "running": sum(j["status"] in ("preparing", "generating", "assembling") for j in jobs),
            "completed": sum(j["status"] == "completed" for j in jobs),
            "failed": sum(j["status"] == "failed" for j in jobs),
        },
        "model_status": "not_configured",
        "worker_note": "O worker é um processo separado e precisa estar iniciado no computador.",
    }

@app.post("/api/jobs")
async def create_job(body: GenerateRequest):
    job = enqueue_job(
        prompt=body.prompt,
        duration_seconds=body.duration_seconds,
        aspect_ratio=body.aspect_ratio,
        references=body.reference_images,
    )
    return {
        "job_id": job["job_id"],
        "status": job["status"],
        "progress": job["progress"],
        "message": job["message"],
    }

@app.get("/api/jobs")
async def recent_jobs():
    return {"jobs": list_jobs(50)}

@app.get("/api/jobs/{job_id}")
async def get_job(job_id: str):
    job = read_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Projeto não encontrado.")
    return job
