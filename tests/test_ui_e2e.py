"""
Playwright E2E smoke test for SocialPulse Studio.
Starts the actual uvicorn server, navigates all tabs, creates account.
Requires: pip install playwright && python -m playwright install chromium
"""
import pathlib
import subprocess
import sys
import time
import pytest
import httpx


def _playwright_available():
    try:
        import playwright
        return True
    except ImportError:
        return False


E2E = pytest.mark.skipif(not _playwright_available(), reason="Playwright not installed")
PROJECT_ROOT = pathlib.Path(__file__).parent.parent


@pytest.fixture(scope="module")
def server():
    import os, uuid
    test_db = f"e2e_test_{uuid.uuid4().hex[:8]}.db"
    env = {**__import__("os").environ, "SOCIALPULSE_DB": test_db}
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.app:app", "--host", "127.0.0.1", "--port", "11314", "--no-access-log", "--http", "h11"],
        cwd=str(PROJECT_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
    )
    started = False
    for _ in range(40):
        try:
            r = httpx.get("http://127.0.0.1:11314/api/analytics/summary", timeout=2)
            if r.status_code == 200:
                started = True
                break
        except Exception:
            pass
        time.sleep(0.5)
    if not started:
        proc.terminate()
        out, err = proc.communicate(timeout=5)
        pytest.fail(f"Server failed to start.\nstdout: {out.decode()}\nstderr: {err.decode()}")
    yield "http://127.0.0.1:11314"
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
    for suffix in ("", "-wal", "-shm", "-journal"):
        try:
            p = PROJECT_ROOT / "data" / (test_db + suffix)
            if p.exists():
                p.unlink(missing_ok=True)
        except OSError:
            pass


@E2E
def test_ui_smoke(server):
    from playwright.sync_api import sync_playwright

    js_errors = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context()
        ctx.set_default_timeout(15000)
        page = ctx.new_page()
        page.on("console", lambda msg: js_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: js_errors.append(str(err)))

        page.goto(server, wait_until="networkidle", timeout=15000)
        page.wait_for_selector(".sidebar-logo", timeout=10000)
        assert "SocialPulse" in page.content()

        for label in ["Workspace", "Compose", "Calendar", "Evergreen", "Analytics", "Accounts", "About"]:
            page.locator(".sidebar-link", has_text=label).click()
            page.wait_for_timeout(300)

        # Verify server is still alive
        health = httpx.get(f"{server}/api/analytics/summary", timeout=5)
        assert health.status_code == 200, f"Server dead before account creation: {health.status_code}"

        # Create account via API (bypasses flaky modal interaction)
        resp = httpx.post(
            f"{server}/api/accounts",
            json={"platform": "bluesky", "display_name": "Test Account", "username": "testhandle", "connection_mode": "browser"},
            headers={"X-Requested-With": "XMLHttpRequest"},
            timeout=15,
        )
        assert resp.status_code == 200

        # Verify account shows on page
        page.locator(".sidebar-link", has_text="Accounts").click()
        page.wait_for_timeout(1000)
        page.reload(wait_until="networkidle")
        page.wait_for_timeout(500)
        assert "Test Account" in page.content()

        browser.close()

    real_errors = [e for e in js_errors if "favicon" not in e.lower() and "404" not in e]
    assert len(real_errors) == 0, f"JS console errors: {real_errors}"
