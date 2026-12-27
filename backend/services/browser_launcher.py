import os
import sys
import logging
import threading
import traceback
from concurrent.futures import Future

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
_lock = threading.Lock()


def _launch_in_thread(account_id: str, platform: str, profile_dir: str, url: str, ready: Future):
    """Runs in a dedicated thread with sync_playwright — no dependency on the caller's event loop."""
    try:
        from playwright.sync_api import sync_playwright

        pw = sync_playwright().start()
        context = pw.chromium.launch_persistent_context(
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

        def _block_trackers(route):
            route.abort()

        for pattern in TRACKER_DOMAINS:
            try:
                context.route(pattern, _block_trackers)
            except Exception:
                pass

        page = context.pages[0] if context.pages else context.new_page()
        page.goto(url, wait_until="domcontentloaded")

        with _lock:
            _sessions[account_id] = {"pw": pw, "context": context, "thread": threading.current_thread()}

        logger.info(f"Launched isolated browser for {account_id} -> {platform}")
        ready.set_result({"status": "launched", "url": url})

        # Keep thread alive while the browser context has pages open.
        # When all pages close (user closes window), this unblocks.
        try:
            context.wait_for_event("close", timeout=0)
        except Exception:
            # wait_for_event with timeout=0 isn't supported; poll instead
            pass

        # Poll until context is closed or removed from _sessions
        import time
        while True:
            time.sleep(1)
            with _lock:
                if account_id not in _sessions:
                    break
            try:
                # If no pages remain, the user closed the window
                if not context.pages:
                    break
            except Exception:
                break

        # Cleanup
        with _lock:
            _sessions.pop(account_id, None)
        try:
            context.close()
        except Exception:
            pass
        try:
            pw.stop()
        except Exception:
            pass
        logger.info(f"Browser session ended for {account_id}")

    except Exception as e:
        tb = traceback.format_exc()
        logger.error(f"Failed to launch browser for {account_id}: {tb}")
        if not ready.done():
            ready.set_result({"status": "error", "error": str(e)})


async def launch_browser_session(account_id: str, platform: str) -> dict:
    with _lock:
        if account_id in _sessions:
            try:
                ctx = _sessions[account_id]["context"]
                if ctx.pages:
                    ctx.pages[0].bring_to_front()
                    return {"status": "already_open", "url": PLATFORM_URLS.get(platform, "")}
            except Exception:
                _sessions.pop(account_id, None)

    profile_dir = os.path.join(DATA_DIR, account_id)
    os.makedirs(profile_dir, exist_ok=True)
    url = PLATFORM_URLS.get(platform, "https://google.com")

    try:
        from playwright.sync_api import sync_playwright  # noqa: F401
    except ImportError:
        return {"status": "error", "error": "Playwright not installed. Run: pip install playwright && python -m playwright install chromium"}

    ready: Future = Future()
    t = threading.Thread(
        target=_launch_in_thread,
        args=(account_id, platform, profile_dir, url, ready),
        daemon=True,
        name=f"pw-{account_id[:8]}",
    )
    t.start()

    # Wait up to 30s for the browser to open or fail
    try:
        result = ready.result(timeout=30)
    except Exception as e:
        return {"status": "error", "error": f"Timeout waiting for browser: {e}"}
    return result


async def close_browser_session(account_id: str) -> None:
    with _lock:
        entry = _sessions.pop(account_id, None)
    if entry:
        try:
            entry["context"].close()
        except Exception:
            pass
        try:
            entry["pw"].stop()
        except Exception:
            pass


def get_open_sessions() -> list[str]:
    with _lock:
        return list(_sessions.keys())
