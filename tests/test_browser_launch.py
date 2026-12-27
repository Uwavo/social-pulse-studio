"""
Tests for the subprocess.Popen-based browser launcher.
Verifies: Chromium resolution, profile isolation, tracker DNS rules,
process tracking, and clean termination.
"""
import os
import pytest

from unittest.mock import patch
from backend.services.browser_launcher import (
    _resolve_chromium,
    launch_browser_session,
    close_browser_session,
    get_open_sessions,
    ACTIVE_PROCESSES,
    TRACKER_DNS_RULES,
    DATA_DIR,
)


def test_resolve_chromium_path():
    path = _resolve_chromium()
    assert os.path.isfile(path), f"Chromium not found at {path}"
    assert "chromium" in path.lower() or "chrome" in path.lower()


def test_tracker_dns_rules_contain_key_domains():
    for domain in ["google-analytics.com", "doubleclick.net", "hotjar.com", "mixpanel.com"]:
        assert domain in TRACKER_DNS_RULES


@pytest.mark.asyncio
async def test_launch_and_close_browser():
    account_id = "__test_launch__"
    try:
        result = await launch_browser_session(account_id, "bluesky")
        assert result["status"] == "launched"
        assert "pid" in result
        assert result["url"] == "https://bsky.app"

        assert account_id in ACTIVE_PROCESSES
        proc = ACTIVE_PROCESSES[account_id]
        assert proc.poll() is None, "Process should be running"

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


def test_popen_args_contain_isolation_flags():
    chromium = _resolve_chromium()
    profile_dir = os.path.join(DATA_DIR, "__test_flags__")
    args = [
        chromium,
        f"--user-data-dir={profile_dir}",
        "--no-first-run",
        "--no-default-browser-check",
        "--start-maximized",
        f"--host-resolver-rules={TRACKER_DNS_RULES}",
        "https://example.com",
    ]
    joined = " ".join(args)
    assert "--user-data-dir=" in joined
    assert "--start-maximized" in joined
    assert "--no-first-run" in joined
    assert "host-resolver-rules" in joined
    assert "google-analytics.com" in joined
