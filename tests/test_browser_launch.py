"""
Verify Playwright persistent context launches and closes on Windows
without NotImplementedError or event loop issues.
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
async def test_playwright_persistent_context_lifecycle():
    if sys.platform == "win32":
        try:
            policy = asyncio.get_event_loop_policy()
            if not isinstance(policy, asyncio.WindowsProactorEventLoopPolicy):
                asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        except Exception:
            pass

    import tempfile, os
    from playwright.async_api import async_playwright

    profile_dir = tempfile.mkdtemp(prefix="sp_test_profile_")

    pw = await async_playwright().start()
    context = await pw.chromium.launch_persistent_context(
        profile_dir,
        headless=True,
        viewport={"width": 800, "height": 600},
    )

    page = context.pages[0] if context.pages else await context.new_page()
    await page.goto("about:blank")
    title = await page.title()
    assert title is not None

    await context.close()
    await pw.stop()

    # Cleanup
    import shutil
    shutil.rmtree(profile_dir, ignore_errors=True)
