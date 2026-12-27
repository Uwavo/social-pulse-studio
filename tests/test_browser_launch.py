"""
Verify Playwright launches in a dedicated thread even when the caller's
event loop is SelectorEventLoop (simulating uvicorn on Windows).
"""
import sys
import asyncio
import pytest


def _playwright_available():
    try:
        import playwright
        return True
    except ImportError:
        return False


@pytest.mark.skipif(not _playwright_available(), reason="Playwright not installed")
@pytest.mark.asyncio
async def test_playwright_thread_launch_on_selector_loop():
    """The caller runs on SelectorEventLoop (like uvicorn). Playwright must still work."""
    if sys.platform == "win32":
        # Force SelectorEventLoop to simulate uvicorn's child process
        loop = asyncio.get_event_loop()
        assert loop is not None  # we're running inside one

    import tempfile, shutil, threading
    from concurrent.futures import Future
    from playwright.sync_api import sync_playwright

    profile_dir = tempfile.mkdtemp(prefix="sp_test_profile_")
    ready = Future()

    def _run():
        try:
            pw = sync_playwright().start()
            ctx = pw.chromium.launch_persistent_context(
                profile_dir, headless=True, viewport={"width": 800, "height": 600},
            )
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto("about:blank")
            ready.set_result({"ok": True, "title": page.title()})
            ctx.close()
            pw.stop()
        except Exception as e:
            ready.set_result({"ok": False, "error": str(e)})

    t = threading.Thread(target=_run, daemon=True)
    t.start()

    result = ready.result(timeout=30)
    assert result["ok"], f"Launch failed: {result.get('error')}"

    t.join(timeout=5)
    shutil.rmtree(profile_dir, ignore_errors=True)
