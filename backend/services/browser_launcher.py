import os
import subprocess
import webbrowser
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

ACTIVE_PROCESSES: dict[str, subprocess.Popen] = {}

_browser_path: str | None = None

_CHROME_PATHS = [
    os.path.join(os.environ.get("PROGRAMFILES", r"C:\Program Files"), "Google", "Chrome", "Application", "chrome.exe"),
    os.path.join(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"), "Google", "Chrome", "Application", "chrome.exe"),
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Google", "Chrome", "Application", "chrome.exe"),
]

_EDGE_PATHS = [
    os.path.join(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"), "Microsoft", "Edge", "Application", "msedge.exe"),
    os.path.join(os.environ.get("PROGRAMFILES", r"C:\Program Files"), "Microsoft", "Edge", "Application", "msedge.exe"),
]


def _find_playwright_chromium() -> str | None:
    ms_pw = os.path.join(os.path.expanduser("~"), "AppData", "Local", "ms-playwright")
    if os.path.isdir(ms_pw):
        for entry in sorted(os.listdir(ms_pw), reverse=True):
            if entry.startswith("chromium") and not entry.startswith("chromium_headless"):
                for chrome_dir in ("chrome-win64", "chrome-win"):
                    candidate = os.path.join(ms_pw, entry, chrome_dir, "chrome.exe")
                    if os.path.isfile(candidate):
                        return candidate
    return None


def _find_browser_executable() -> str:
    global _browser_path
    if _browser_path and os.path.isfile(_browser_path):
        return _browser_path

    for p in _CHROME_PATHS:
        if p and os.path.isfile(p):
            _browser_path = p
            return _browser_path

    for p in _EDGE_PATHS:
        if p and os.path.isfile(p):
            _browser_path = p
            return _browser_path

    pw = _find_playwright_chromium()
    if pw:
        _browser_path = pw
        return _browser_path

    raise RuntimeError("No browser found. Install Google Chrome, Microsoft Edge, or run: python -m playwright install chromium")


def launch_fast_tab(platform: str) -> dict:
    url = PLATFORM_URLS.get(platform, "https://www.google.com")
    webbrowser.open_new_tab(url)
    logger.info(f"Fast tab opened: {url}")
    return {"status": "launched", "url": url, "mode": "fast_tab"}


async def launch_browser_session(account_id: str, platform: str, mode: str = "isolated") -> dict:
    if mode == "fast_tab":
        return launch_fast_tab(platform)

    if account_id in ACTIVE_PROCESSES:
        proc = ACTIVE_PROCESSES[account_id]
        if proc.poll() is None:
            return {"status": "already_open", "pid": proc.pid}
        del ACTIVE_PROCESSES[account_id]

    url = PLATFORM_URLS.get(platform, "https://www.google.com")
    profile_dir = os.path.join(DATA_DIR, account_id)
    os.makedirs(profile_dir, exist_ok=True)

    browser = _find_browser_executable()

    args = [
        browser,
        f"--user-data-dir={profile_dir}",
        "--no-first-run",
        "--no-default-browser-check",
        "--start-maximized",
        "--disable-background-networking",
        "--disable-sync",
        "--metrics-recording-only",
        url,
    ]

    logger.info(f"Launching {os.path.basename(browser)} for {account_id} ({platform}): {url}")
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ACTIVE_PROCESSES[account_id] = proc
    return {"status": "launched", "url": url, "pid": proc.pid, "mode": "isolated"}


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
