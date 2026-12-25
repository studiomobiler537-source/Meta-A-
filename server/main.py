import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, HttpUrl

from server.providers.unconfigured import UnconfiguredVideoProvider
from server.providers.base import VideoJobRequest

app = FastAPI(title="Frame Studio API", version="0.1.0")
provider = UnconfiguredVideoProvider()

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

provider = UnconfiguredVideoProvider()


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=10, max_length=20000)
    duration_minutes: int = Field(default=1, ge=1, le=24)
    aspect_ratio: str = Field(default="16:9", pattern=r"^(16:9|9:16|1:1)$")
    reference_images: list[HttpUrl] = Field(default_factory=list, max_length=8)


@app.get("/api/health")
async def health():
    return {
        "ok": True,
        "service": "Frame Studio API",
        "video_generation": "not_configured",
        "message": "Planejamento disponível; renderização real ainda não configurada.",
    }


@app.post("/api/jobs")
async def create_job(body: GenerateRequest):
    request = VideoJobRequest(
        prompt=body.prompt,
        duration_seconds=body.duration_minutes * 60,
        aspect_ratio=body.aspect_ratio,
        reference_images=[str(url) for url in body.reference_images],
    )
    try:
        job = await provider.submit(request)
        return {
            "job_id": job.job_id,
            "status": job.status,
            "message": job.message,
            "output_url": job.output_url,
        }
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/api/jobs/{job_id}")
async def get_job(job_id: str):
    try:
        job = await provider.get_job(job_id)
        return {
            "job_id": job.job_id,
            "status": job.status,
            "message": job.message,
            "output_url": job.output_url,
        }
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
