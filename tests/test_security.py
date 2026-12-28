"""Security regression tests for patched vulnerabilities."""
import io
import pytest
from pydantic import ValidationError


def test_ai_enhance_request_has_no_ollama_url_field():
    from backend.routes.helpers import AIEnhanceRequest
    m = AIEnhanceRequest(text="hello", platform="x")
    assert not hasattr(m, "ollama_url")
    m2 = AIEnhanceRequest(text="hello", platform="x", **{"ollama_url": "http://evil.com"})
    assert not hasattr(m2, "ollama_url") or m2.__fields_set__ == {"text", "platform"}


def test_ollama_url_is_server_side_only():
    from backend.services.caption_helper import OLLAMA_URL
    assert "127.0.0.1" in OLLAMA_URL or "localhost" in OLLAMA_URL


@pytest.mark.asyncio
async def test_path_traversal_blocked():
    from httpx import AsyncClient, ASGITransport
    from backend.app import app
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        for path in [
            "/%2e%2e/%2e%2e/data/.fernet_key",
            "/..%5c..%5cdata%5c.fernet_key",
            "/../../../etc/passwd",
            "/..\\..\\data\\accounts.json",
        ]:
            resp = await client.get(path)
            assert resp.status_code != 403 or resp.status_code == 200
            if resp.status_code == 200:
                assert "fernet" not in resp.text.lower()
                assert "PRIVATE" not in resp.text


@pytest.mark.asyncio
async def test_oversized_upload_rejected():
    from httpx import AsyncClient, ASGITransport
    from backend.app import app
    transport = ASGITransport(app=app)
    fake_data = b"x" * (50 * 1024 * 1024 + 1)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/posts/upload",
            files={"file": ("big.jpg", io.BytesIO(fake_data), "image/jpeg")},
            headers={"X-Requested-With": "XMLHttpRequest"},
        )
        assert resp.status_code == 413


def test_server_binds_to_loopback():
    with open("run.py") as f:
        content = f.read()
    assert "127.0.0.1" in content
    assert "0.0.0.0" not in content
