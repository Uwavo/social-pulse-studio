import httpx
from datetime import datetime, timezone
from backend.adapters.base import BaseAdapter, PublishResult


class BlueskyAdapter(BaseAdapter):
    async def publish(self, content: str, media_paths: list[str], credentials: dict) -> PublishResult:
        handle = credentials.get("handle", "")
        app_password = credentials.get("app_password", "")
        if not handle or not app_password:
            return PublishResult(success=False, error="Missing Bluesky handle or app_password")

        try:
            async with httpx.AsyncClient() as client:
                session_resp = await client.post(
                    "https://bsky.social/xrpc/com.atproto.server.createSession",
                    json={"identifier": handle, "password": app_password},
                )
                session_resp.raise_for_status()
                session = session_resp.json()

                record = {
                    "$type": "app.bsky.feed.post",
                    "text": content[:300],
                    "createdAt": datetime.now(timezone.utc).isoformat(),
                }

                resp = await client.post(
                    "https://bsky.social/xrpc/com.atproto.repo.createRecord",
                    headers={"Authorization": f"Bearer {session['accessJwt']}"},
                    json={
                        "repo": session["did"],
                        "collection": "app.bsky.feed.post",
                        "record": record,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                rkey = data["uri"].split("/")[-1]
                url = f"https://bsky.app/profile/{handle}/post/{rkey}"
                return PublishResult(success=True, post_url=url)
        except Exception as e:
            return PublishResult(success=False, error=str(e))
