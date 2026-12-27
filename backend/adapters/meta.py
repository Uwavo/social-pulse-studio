import httpx
from backend.adapters.base import BaseAdapter, PublishResult


class MetaAdapter(BaseAdapter):
    async def publish(self, content: str, media_paths: list[str], credentials: dict) -> PublishResult:
        access_token = credentials.get("access_token", "")
        page_id = credentials.get("page_id", "")
        if not access_token or not page_id:
            return PublishResult(success=False, error="Missing Meta access_token or page_id")

        try:
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    f"https://graph.facebook.com/v19.0/{page_id}/feed",
                    params={"access_token": access_token},
                    json={"message": content[:63206]},
                )
                resp.raise_for_status()
                post_id = resp.json().get("id", "")
                return PublishResult(success=True, post_url=f"https://facebook.com/{post_id}")
        except Exception as e:
            return PublishResult(success=False, error=str(e))
