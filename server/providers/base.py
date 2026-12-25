from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class VideoJobRequest:
    prompt: str
    duration_seconds: int
    aspect_ratio: str = "16:9"
    reference_images: list[str] | None = None


@dataclass
class VideoJob:
    job_id: str
    status: str
    message: str
    output_url: str | None = None
    metadata: dict[str, Any] | None = None


class VideoProvider(ABC):
    """Implement this interface for a real, licensed video-generation provider.

    Provider credentials must be read from server-side environment variables.
    Never send credentials to the browser.
    """

    @abstractmethod
    async def submit(self, request: VideoJobRequest) -> VideoJob:
        raise NotImplementedError

    @abstractmethod
    async def get_job(self, job_id: str) -> VideoJob:
        raise NotImplementedError
