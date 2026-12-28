"""Tests for GET /api/profile and PUT /api/profile."""
import pytest
from httpx import AsyncClient, ASGITransport
from backend.app import app

transport = ASGITransport(app=app)
CSRF = {"X-Requested-With": "XMLHttpRequest"}


@pytest.mark.asyncio
async def test_get_profile_returns_defaults():
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        resp = await c.get("/api/profile")
        assert resp.status_code == 200
        data = resp.json()
        assert data["studio_handle"] == "Uwavo"
        assert data["timezone"] == "Europe/London"
        assert "stats" in data
        assert "connected_accounts" in data["stats"]


@pytest.mark.asyncio
async def test_update_profile_saves():
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        resp = await c.put("/api/profile", json={
            "display_name": "Test User",
            "studio_handle": "MyStudio",
            "bio": "Hello world",
            "timezone": "America/New_York",
            "default_niche": "Tech",
        }, headers=CSRF)
        assert resp.status_code == 200
        assert resp.json()["display_name"] == "Test User"
        assert resp.json()["default_niche"] == "Tech"


@pytest.mark.asyncio
async def test_update_profile_requires_csrf():
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        resp = await c.put("/api/profile", json={"display_name": "No CSRF"})
        assert resp.status_code == 403


@pytest.mark.asyncio
async def test_update_profile_validates_length():
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        resp = await c.put("/api/profile", json={
            "display_name": "x" * 101,
            "studio_handle": "ok",
            "bio": "",
            "timezone": "UTC",
            "default_niche": "",
        }, headers=CSRF)
        assert resp.status_code == 422
