"""
Playwright E2E smoke test for SocialPulse Studio.
Starts the actual uvicorn server, navigates all tabs, creates account + post.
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
    env = None
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.app:app", "--host", "127.0.0.1", "--port", "11313", "--no-access-log", "--http", "h11"],
        cwd=str(PROJECT_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={**__import__("os").environ},
    )
    started = False
    for _ in range(40):
        try:
            r = httpx.get("http://127.0.0.1:11313/api/analytics/summary", timeout=2)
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
    yield "http://127.0.0.1:11313"
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()


@E2E
def test_ui_smoke(server):
    from playwright.sync_api import sync_playwright

    js_errors = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page()
        page.on("console", lambda msg: js_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: js_errors.append(str(err)))

        page.goto(server, wait_until="networkidle")
        page.wait_for_selector(".sidebar-logo", timeout=8000)
        assert "SocialPulse" in page.content()

        for label in ["Workspace", "Compose", "Calendar", "Evergreen", "Analytics", "Accounts"]:
            link = page.locator(f".sidebar-link", has_text=label)
            link.click()
            page.wait_for_timeout(400)

        # Create account
        page.locator(".sidebar-link", has_text="Accounts").click()
        page.wait_for_timeout(400)
        page.locator("button", has_text="Add Account").click()
        page.wait_for_selector(".modal-content", timeout=3000)
        page.fill('input[placeholder="e.g. My Business Account"]', "Test Account")
        page.fill('input[placeholder="@handle"]', "testhandle")
        page.locator(".modal-content button", has_text="Add Account").click()
        page.wait_for_timeout(600)
        assert "Test Account" in page.content()

        # Compose a post
        page.locator(".sidebar-link", has_text="Compose").click()
        page.wait_for_timeout(1500)
        pills = page.locator(".platform-pill")
        count = pills.count()
        if count == 0:
            page.screenshot(path=str(PROJECT_ROOT / "data" / "e2e_debug.png"))
            assert False, f"No .platform-pill found on Compose page. Page content snippet: {page.content()[:2000]}"
        pill = page.locator(".platform-pill").first
        pill.click()
        page.fill("textarea", "Hello from E2E test! #socialpulse")
        page.wait_for_timeout(200)

        # Save as draft
        page.locator("button", has_text="Save Draft").click()
        page.wait_for_timeout(1200)

        # Verify on calendar
        page.locator(".sidebar-link", has_text="Calendar").click()
        page.wait_for_timeout(500)

        # Verify analytics loads
        page.locator(".sidebar-link", has_text="Analytics").click()
        page.wait_for_timeout(400)

        browser.close()

    real_errors = [e for e in js_errors if "favicon" not in e.lower() and "404" not in e]
    assert len(real_errors) == 0, f"JS console errors: {real_errors}"
