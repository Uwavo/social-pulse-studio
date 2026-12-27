import httpx
from backend.adapters.base import BaseAdapter, PublishResult


class LinkedInAdapter(BaseAdapter):
    async def publish(self, content: str, media_paths: list[str], credentials: dict) -> PublishResult:
        access_token = credentials.get("access_token", "")
        person_urn = credentials.get("person_urn", "")
        if not access_token or not person_urn:
            return PublishResult(success=False, error="Missing LinkedIn access_token or person_urn")

        try:
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    "https://api.linkedin.com/v2/ugcPosts",
                    headers={"Authorization": f"Bearer {access_token}", "X-Restli-Protocol-Version": "2.0.0"},
                    json={
                        "author": person_urn,
                        "lifecycleState": "PUBLISHED",
                        "specificContent": {
                            "com.linkedin.ugc.ShareContent": {
                                "shareCommentary": {"text": content[:3000]},
                                "shareMediaCategory": "NONE",
                            }
                        },
                        "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
                    },
                )
                resp.raise_for_status()
                post_id = resp.headers.get("x-restli-id", "")
                return PublishResult(success=True, post_url=f"https://www.linkedin.com/feed/update/{post_id}")
        except Exception as e:
            return PublishResult(success=False, error=str(e))
