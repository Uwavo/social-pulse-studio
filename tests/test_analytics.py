import pytest
from tests.conftest import CSRF


@pytest.mark.asyncio
async def test_analytics_summary(client):
    resp = await client.get("/api/analytics/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert "total" in data
    assert "published" in data
    assert data["total"] == 0
