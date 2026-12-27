import pytest


@pytest.mark.asyncio
async def test_hashtag_suggestions(client):
    resp = await client.get("/api/helpers/hashtags?text=marketing+strategy")
    assert resp.status_code == 200
    data = resp.json()
    assert "hashtags" in data
    assert len(data["hashtags"]) > 0


@pytest.mark.asyncio
async def test_adapt_content(client):
    resp = await client.get("/api/helpers/adapt?text=Hello+world&platform=x")
    assert resp.status_code == 200
    assert resp.json()["limit"] == 280
