import httpx
from backend.adapters.base import BaseAdapter, PublishResult


class XTwitterAdapter(BaseAdapter):
    async def publish(self, content: str, media_paths: list[str], credentials: dict) -> PublishResult:
        bearer_token = credentials.get("bearer_token", "")
        api_key = credentials.get("api_key", "")
        api_secret = credentials.get("api_secret", "")
        access_token = credentials.get("access_token", "")
        access_secret = credentials.get("access_token_secret", "")

        if not bearer_token:
            return PublishResult(success=False, error="Missing X/Twitter bearer_token")

        try:
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    "https://api.twitter.com/2/tweets",
                    headers={"Authorization": f"Bearer {bearer_token}"},
                    json={"text": content[:280]},
                )
                resp.raise_for_status()
                data = resp.json()
                tweet_id = data["data"]["id"]
                return PublishResult(success=True, post_url=f"https://x.com/i/status/{tweet_id}")
        except Exception as e:
            return PublishResult(success=False, error=str(e))
