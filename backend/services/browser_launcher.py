import os
import asyncio

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "profiles")

PLATFORM_URLS = {
    "x": "https://x.com",
    "instagram": "https://www.instagram.com",
    "tiktok": "https://www.tiktok.com",
    "linkedin": "https://www.linkedin.com",
    "facebook": "https://www.facebook.com",
    "youtube": "https://studio.youtube.com",
    "threads": "https://www.threads.net",
    "bluesky": "https://bsky.app",
}

_browsers: dict[str, object] = {}


async def launch_browser_session(account_id: str, platform: str) -> dict:
    profile_dir = os.path.join(DATA_DIR, account_id)
    os.makedirs(profile_dir, exist_ok=True)
    url = PLATFORM_URLS.get(platform, "https://google.com")

    from playwright.async_api import async_playwright
    pw = await async_playwright().start()
    context = await pw.chromium.launch_persistent_context(
        profile_dir,
        headless=False,
        viewport={"width": 1280, "height": 900},
        args=["--disable-blink-features=AutomationControlled"],
    )
    page = context.pages[0] if context.pages else await context.new_page()
    await page.goto(url)
    _browsers[account_id] = {"pw": pw, "context": context}
    return {"status": "launched", "url": url}


async def close_browser_session(account_id: str) -> None:
    entry = _browsers.pop(account_id, None)
    if entry:
        await entry["context"].close()
        await entry["pw"].stop()
