import os
import subprocess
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

TRACKER_DNS_RULES = ",".join([
    "MAP *google-analytics.com 127.0.0.1",
    "MAP *doubleclick.net 127.0.0.1",
    "MAP *googletagmanager.com 127.0.0.1",
    "MAP *hotjar.com 127.0.0.1",
    "MAP *clarity.ms 127.0.0.1",
    "MAP *mixpanel.com 127.0.0.1",
    "MAP *amplitude.com 127.0.0.1",
    "MAP *segment.io 127.0.0.1",
])

ACTIVE_PROCESSES: dict[str, subprocess.Popen] = {}

_chromium_path: str | None = None


def _resolve_chromium() -> str:
    """Find Playwright's installed Chromium binary without starting the Playwright server."""
    global _chromium_path
    if _chromium_path and os.path.isfile(_chromium_path):
        return _chromium_path

    try:
        from playwright._impl._driver import compute_driver_executable
        driver_exe, _ = compute_driver_executable()
        browsers_dir = os.path.join(os.path.dirname(driver_exe), "..", "driver", "package", ".local-browsers")
        if not os.path.isdir(browsers_dir):
            browsers_dir = os.path.join(os.path.expanduser("~"), "AppData", "Local", "ms-playwright")
        if os.path.isdir(browsers_dir):
            for entry in sorted(os.listdir(browsers_dir), reverse=True):
                if entry.startswith("chromium"):
                    for chrome_dir in ("chrome-win64", "chrome-win"):
                        candidate = os.path.join(browsers_dir, entry, chrome_dir, "chrome.exe")
                        if os.path.isfile(candidate):
                            _chromium_path = candidate
                            return _chromium_path
    except Exception:
        pass

    ms_pw = os.path.join(os.path.expanduser("~"), "AppData", "Local", "ms-playwright")
    if os.path.isdir(ms_pw):
        for entry in sorted(os.listdir(ms_pw), reverse=True):
            if entry.startswith("chromium") and not entry.startswith("chromium_headless"):
                for chrome_dir in ("chrome-win64", "chrome-win"):
                    candidate = os.path.join(ms_pw, entry, chrome_dir, "chrome.exe")
                    if os.path.isfile(candidate):
                        _chromium_path = candidate
                        return _chromium_path

    raise RuntimeError("Could not find Playwright Chromium executable. Run: python -m playwright install chromium")


async def launch_browser_session(account_id: str, platform: str) -> dict:
    if account_id in ACTIVE_PROCESSES:
        proc = ACTIVE_PROCESSES[account_id]
        if proc.poll() is None:
            return {"status": "already_open", "pid": proc.pid}
        del ACTIVE_PROCESSES[account_id]

    url = PLATFORM_URLS.get(platform, "https://www.google.com")
    profile_dir = os.path.join(DATA_DIR, account_id)
    os.makedirs(profile_dir, exist_ok=True)

    chromium = _resolve_chromium()

    args = [
        chromium,
        f"--user-data-dir={profile_dir}",
        "--no-first-run",
        "--no-default-browser-check",
        "--start-maximized",
        f"--host-resolver-rules={TRACKER_DNS_RULES}",
        url,
    ]

    logger.info(f"Launching Chromium for {account_id} ({platform}): {url}")
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ACTIVE_PROCESSES[account_id] = proc
    return {"status": "launched", "url": url, "pid": proc.pid}


async def close_browser_session(account_id: str) -> None:
    proc = ACTIVE_PROCESSES.pop(account_id, None)
    if proc and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        logger.info(f"Closed browser for {account_id}")


def get_open_sessions() -> list[str]:
    closed = [aid for aid, proc in ACTIVE_PROCESSES.items() if proc.poll() is not None]
    for aid in closed:
        del ACTIVE_PROCESSES[aid]
    return list(ACTIVE_PROCESSES.keys())
