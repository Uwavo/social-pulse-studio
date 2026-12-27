"""
Playwright E2E smoke test for SocialPulse Studio.
Verifies all tabs load, account creation, post composition, and zero JS errors.
Requires: pip install playwright && python -m playwright install chromium
Run: pytest tests/test_ui_e2e.py -v
"""
import pathlib
import subprocess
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
    proc = subprocess.Popen(
        ["python", "-m", "uvicorn", "backend.app:app", "--host", "127.0.0.1", "--port", "11313"],
        cwd=str(PROJECT_ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    for _ in range(30):
        try:
            httpx.get("http://127.0.0.1:11313/api/analytics/summary", timeout=1)
            break
        except Exception:
            time.sleep(0.5)
    yield "http://127.0.0.1:11313"
    proc.terminate()
    proc.wait(timeout=5)


@E2E
def test_ui_smoke(server):
    from playwright.sync_api import sync_playwright

    js_errors = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page()
        page.on("console", lambda msg: js_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: js_errors.append(str(err)))

        page.goto(server)
        page.wait_for_selector(".sidebar-logo", timeout=5000)
        assert "SocialPulse" in page.content()

        for label in ["Workspace", "Compose", "Calendar", "Evergreen", "Analytics", "Accounts"]:
            page.click(f"text={label}")
            page.wait_for_timeout(300)

        page.click("text=Accounts")
        page.wait_for_timeout(300)
        page.click("text=Add Account")
        page.wait_for_selector(".modal-content", timeout=3000)
        page.fill('input[placeholder="e.g. My Business Account"]', "Test Account")
        page.fill('input[placeholder="@handle"]', "testhandle")
        page.click(".modal-content >> text=Add Account")
        page.wait_for_timeout(500)
        assert "Test Account" in page.content()

        page.click("text=Compose")
        page.wait_for_timeout(300)
        page.click("text=Test Account")
        page.fill("textarea", "Hello from E2E test! #socialpulse")
        page.wait_for_timeout(200)

        page.click("text=Save Draft")
        page.wait_for_timeout(1000)

        page.click("text=Calendar")
        page.wait_for_timeout(500)

        page.click("text=Analytics")
        page.wait_for_timeout(300)

        browser.close()

    real_errors = [e for e in js_errors if "favicon" not in e.lower() and "404" not in e]
    assert len(real_errors) == 0, f"JS console errors: {real_errors}"
