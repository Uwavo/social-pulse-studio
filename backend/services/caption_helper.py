import os
import re
import httpx

PLATFORM_LIMITS = {
    "x": 280,
    "bluesky": 300,
    "instagram": 2200,
    "linkedin": 3000,
    "facebook": 63206,
    "tiktok": 2200,
    "youtube": 5000,
    "threads": 500,
}

HASHTAG_PATTERNS = {
    "marketing": ["#marketing", "#digitalmarketing", "#socialmedia", "#growthhacking"],
    "tech": ["#tech", "#technology", "#innovation", "#coding"],
    "business": ["#business", "#entrepreneur", "#startup", "#success"],
    "lifestyle": ["#lifestyle", "#motivation", "#inspiration", "#dailylife"],
}


def suggest_hashtags(text: str, count: int = 5) -> list[str]:
    text_lower = text.lower()
    tags = set()
    for category, hashtags in HASHTAG_PATTERNS.items():
        if category in text_lower or any(h[1:] in text_lower for h in hashtags):
            tags.update(hashtags[:count])
    if not tags:
        tags = {"#trending", "#fyp", "#viral"}
    return sorted(tags)[:count]


def adapt_content(text: str, platform: str) -> str:
    limit = PLATFORM_LIMITS.get(platform, 5000)
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")


async def ai_enhance(text: str, platform: str) -> str:
    prompt = f"Rewrite this social media post for {platform} (max {PLATFORM_LIMITS.get(platform, 2200)} chars). Keep the meaning, make it engaging:\n\n{text}"
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{OLLAMA_URL}/api/generate",
                json={"model": "llama3.2", "prompt": prompt, "stream": False},
            )
            resp.raise_for_status()
            return resp.json().get("response", text).strip()
    except Exception:
        return text
