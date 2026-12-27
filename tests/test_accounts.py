import pytest
from tests.conftest import CSRF


@pytest.mark.asyncio
async def test_create_and_list_accounts(client):
    resp = await client.post("/api/accounts", json={
        "platform": "bluesky", "display_name": "Test Bluesky", "connection_mode": "browser"
    }, headers=CSRF)
    assert resp.status_code == 200
    data = resp.json()
    assert data["platform"] == "bluesky"
    account_id = data["id"]

    resp = await client.get("/api/accounts")
    assert resp.status_code == 200
    accounts = resp.json()
    assert len(accounts) == 1
    assert accounts[0]["display_name"] == "Test Bluesky"


@pytest.mark.asyncio
async def test_update_account(client):
    resp = await client.post("/api/accounts", json={
        "platform": "x", "display_name": "Twitter Acct", "connection_mode": "api"
    }, headers=CSRF)
    aid = resp.json()["id"]

    resp = await client.put(f"/api/accounts/{aid}", json={"display_name": "Updated X"}, headers=CSRF)
    assert resp.status_code == 200

    resp = await client.get("/api/accounts")
    assert resp.json()[0]["display_name"] == "Updated X"


@pytest.mark.asyncio
async def test_delete_account(client):
    resp = await client.post("/api/accounts", json={
        "platform": "linkedin", "display_name": "LI Account"
    }, headers=CSRF)
    aid = resp.json()["id"]

    resp = await client.delete(f"/api/accounts/{aid}", headers=CSRF)
    assert resp.status_code == 200

    resp = await client.get("/api/accounts")
    assert len(resp.json()) == 0


@pytest.mark.asyncio
async def test_csrf_required(client):
    resp = await client.post("/api/accounts", json={
        "platform": "x", "display_name": "No CSRF"
    })
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_invalid_platform(client):
    resp = await client.post("/api/accounts", json={
        "platform": "myspace", "display_name": "Bad"
    }, headers=CSRF)
    assert resp.status_code == 422
