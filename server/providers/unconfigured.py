from .base import VideoJob, VideoJobRequest, VideoProvider


class UnconfiguredVideoProvider(VideoProvider):
    async def submit(self, request: VideoJobRequest) -> VideoJob:
        raise RuntimeError(
            "Nenhum provedor de geração de vídeo foi configurado. "
            "O planejamento funciona, mas a renderização real ainda não está disponível."
        )

    async def get_job(self, job_id: str) -> VideoJob:
        raise RuntimeError("Nenhum provedor de geração de vídeo foi configurado.")
