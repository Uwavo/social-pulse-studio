from backend.adapters.base import BaseAdapter, PublishResult


class StubAdapter(BaseAdapter):
    async def publish(self, content: str, media_paths: list[str], credentials: dict) -> PublishResult:
        return PublishResult(success=False, error="This platform adapter is not yet implemented. Use browser session mode.")
