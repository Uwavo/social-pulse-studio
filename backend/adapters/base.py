from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class PublishResult:
    success: bool
    post_url: str = ""
    error: str = ""


class BaseAdapter(ABC):
    @abstractmethod
    async def publish(self, content: str, media_paths: list[str], credentials: dict) -> PublishResult:
        ...
