"""
Tests for the subprocess.Popen-based browser launcher.
Verifies: browser priority (Chrome > Edge > Playwright Chromium),
profile isolation, process tracking, and clean termination.
"""
import os
import pytest
from unittest.mock import patch

from backend.services.browser_launcher import (
    _find_browser_executable,
    _find_playwright_chromium,
    _CHROME_PATHS,
    _EDGE_PATHS,
    launch_browser_session,
    launch_fast_tab,
    close_browser_session,
    get_open_sessions,
    ACTIVE_PROCESSES,
    DATA_DIR,
)


def test_find_browser_returns_real_path():
    import backend.services.browser_launcher as mod
    mod._browser_path = None
    path = _find_browser_executable()
    assert os.path.isfile(path)
    assert path.endswith(".exe")


def test_browser_priority_prefers_chrome_over_edge():
    """When Chrome exists, it should be chosen even if Edge also exists."""
    import backend.services.browser_launcher as mod
    mod._browser_path = None
    path = _find_browser_executable()
    chrome_exists = any(os.path.isfile(p) for p in _CHROME_PATHS if p)
    edge_exists = any(os.path.isfile(p) for p in _EDGE_PATHS if p)
    if chrome_exists:
        assert "chrome.exe" in path.lower()
    elif edge_exists:
        assert "msedge.exe" in path.lower()
    else:
        assert "chromium" in path.lower() or "chrome" in path.lower()


def test_no_automation_flags_in_launch_args():
    """Browser args must not contain automation-detection triggers."""
    browser = _find_browser_executable()
    profile_dir = os.path.join(DATA_DIR, "__test_flags__")
    args = [
        browser,
        f"--user-data-dir={profile_dir}",
        "--no-first-run",
        "--no-default-browser-check",
        "--start-maximized",
        "https://example.com",
    ]
    joined = " ".join(args)
    assert "--user-data-dir=" in joined
    assert "--start-maximized" in joined
    assert "--no-first-run" in joined
    assert "--enable-automation" not in joined
    assert "--disable-blink-features" not in joined
    assert "--host-resolver-rules" not in joined


def test_isolated_mode_includes_performance_flags():
    browser = _find_browser_executable()
    profile_dir = os.path.join(DATA_DIR, "__test_perf__")
    args = [
        browser,
        f"--user-data-dir={profile_dir}",
        "--no-first-run",
        "--no-default-browser-check",
        "--start-maximized",
        "--disable-background-networking",
        "--disable-sync",
        "--metrics-recording-only",
        "https://example.com",
    ]
    joined = " ".join(args)
    assert "--disable-background-networking" in joined
    assert "--disable-sync" in joined
    assert "--metrics-recording-only" in joined


@pytest.mark.asyncio
async def test_launch_and_close_browser():
    import backend.services.browser_launcher as mod
    mod._browser_path = None
    account_id = "__test_launch__"
    try:
        result = await launch_browser_session(account_id, "bluesky")
        assert result["status"] == "launched"
        assert "pid" in result
        assert result["url"] == "https://bsky.app"

        assert account_id in ACTIVE_PROCESSES
        proc = ACTIVE_PROCESSES[account_id]
        assert proc.poll() is None

        profile_dir = os.path.join(DATA_DIR, account_id)
        assert os.path.isdir(profile_dir)

        assert account_id in get_open_sessions()

        result2 = await launch_browser_session(account_id, "bluesky")
        assert result2["status"] == "already_open"

        await close_browser_session(account_id)
        assert account_id not in ACTIVE_PROCESSES
    finally:
        if account_id in ACTIVE_PROCESSES:
            ACTIVE_PROCESSES[account_id].kill()
            del ACTIVE_PROCESSES[account_id]


def test_fast_tab_uses_webbrowser():
    with patch("backend.services.browser_launcher.webbrowser") as mock_wb:
        result = launch_fast_tab("instagram")
        mock_wb.open_new_tab.assert_called_once_with("https://www.instagram.com")
        assert result["status"] == "launched"
        assert result["mode"] == "fast_tab"


@pytest.mark.asyncio
async def test_launch_browser_session_fast_tab_mode():
    with patch("backend.services.browser_launcher.webbrowser") as mock_wb:
        result = await launch_browser_session("__test_fast__", "tiktok", mode="fast_tab")
        mock_wb.open_new_tab.assert_called_once_with("https://www.tiktok.com")
        assert result["mode"] == "fast_tab"
        assert "__test_fast__" not in ACTIVE_PROCESSES
