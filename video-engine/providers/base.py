from abc import ABC, abstractmethod
from typing import Any, Callable

class VideoProvider(ABC):
    """A real adapter must render and return an existing MP4 path."""
    name = "base"

    @abstractmethod
    def generate(self, job: dict[str, Any], progress: Callable[[float, str, str], None]) -> str:
        """Generate a real video and return its absolute MP4 path."""
        raise NotImplementedError
