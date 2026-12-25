from typing import Any, Callable
from .base import VideoProvider

class UnconfiguredProvider(VideoProvider):
    name = "unconfigured"

    def generate(self, job: dict[str, Any], progress: Callable[[float, str, str], None]) -> str:
        raise RuntimeError(
            "Nenhum modelo de vídeo foi instalado/configurado. "
            "O trabalho permanece salvo e não será marcado como concluído."
        )
