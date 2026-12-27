import os
import asyncio
import logging

logger = logging.getLogger("socialpulse.browser")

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

TRACKER_DOMAINS = [
    "*://*.doubleclick.net/*",
    "*://*.google-analytics.com/*",
    "*://*.googletagmanager.com/*",
    "*://*.facebook.com/tr*",
    "*://*.analytics.tiktok.com/*",
    "*://*.snap.licdn.com/*",
    "*://*.bat.bing.com/*",
    "*://*.hotjar.com/*",
    "*://*.clarity.ms/*",
    "*://*.segment.io/*",
    "*://*.mixpanel.com/*",
    "*://*.amplitude.com/*",
]

_sessions: dict[str, dict] = {}


async def launch_browser_session(account_id: str, platform: str) -> dict:
    if account_id in _sessions:
        try:
            ctx = _sessions[account_id]["context"]
            pages = ctx.pages
            if pages:
                await pages[0].bring_to_front()
                return {"status": "already_open", "url": PLATFORM_URLS.get(platform, "")}
        except Exception:
            await _cleanup_session(account_id)

    profile_dir = os.path.join(DATA_DIR, account_id)
    os.makedirs(profile_dir, exist_ok=True)
    url = PLATFORM_URLS.get(platform, "https://google.com")

    try:
        from playwright.async_api import async_playwright
    except ImportError:
        return {"status": "error", "error": "Playwright not installed. Run: pip install playwright && python -m playwright install chromium"}

    pw = await async_playwright().start()
    context = await pw.chromium.launch_persistent_context(
        profile_dir,
        headless=False,
        viewport={"width": 1280, "height": 900},
        args=[
            "--disable-blink-features=AutomationControlled",
            "--disable-features=IsolateOrigins,site-per-process",
        ],
        ignore_default_args=["--enable-automation"],
        extra_http_headers={
            "Referrer-Policy": "no-referrer",
        },
        java_script_enabled=True,
        bypass_csp=False,
        locale="en-GB",
        timezone_id="Europe/London",
    )

    async def _block_trackers(route):
        await route.abort()

    for pattern in TRACKER_DOMAINS:
        try:
            await context.route(pattern, _block_trackers)
        except Exception:
            pass

    page = context.pages[0] if context.pages else await context.new_page()
    await page.goto(url, wait_until="domcontentloaded")

    _sessions[account_id] = {"pw": pw, "context": context}
    logger.info(f"Launched isolated browser for {account_id} -> {platform}")
    return {"status": "launched", "url": url}


async def close_browser_session(account_id: str) -> None:
    await _cleanup_session(account_id)


async def _cleanup_session(account_id: str) -> None:
    entry = _sessions.pop(account_id, None)
    if entry:
        try:
            await entry["context"].close()
        except Exception:
            pass
        try:
            await entry["pw"].stop()
        except Exception:
            pass


def get_open_sessions() -> list[str]:
    return list(_sessions.keys())
