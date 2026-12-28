import pytest
from tests.conftest import CSRF


async def _make_account(client):
    resp = await client.post("/api/accounts", json={
        "platform": "bluesky", "display_name": "Test", "connection_mode": "api"
    }, headers=CSRF)
    return resp.json()["id"]


@pytest.mark.asyncio
async def test_create_draft_post(client):
    aid = await _make_account(client)
    resp = await client.post("/api/posts", json={
        "account_ids": [aid], "content": "Hello world!", "status": "draft"
    }, headers=CSRF)
    assert resp.status_code == 200
    post = resp.json()
    assert post["status"] == "draft"
    assert post["content"] == "Hello world!"


@pytest.mark.asyncio
async def test_schedule_post(client):
    aid = await _make_account(client)
    resp = await client.post("/api/posts", json={
        "account_ids": [aid], "content": "Scheduled post",
        "status": "draft", "scheduled_at": "2025-06-01T10:00:00"
    }, headers=CSRF)
    assert resp.status_code == 200
    assert resp.json()["status"] == "scheduled"


@pytest.mark.asyncio
async def test_evergreen_post(client):
    aid = await _make_account(client)
    resp = await client.post("/api/posts", json={
        "account_ids": [aid], "content": "Evergreen content",
        "evergreen": True, "evergreen_interval_days": 14
    }, headers=CSRF)
    assert resp.status_code == 200
    post = resp.json()
    assert post["status"] == "evergreen"
    assert post["evergreen"] is True
    assert post["evergreen_interval_days"] == 14


@pytest.mark.asyncio
async def test_list_posts_filter(client):
    aid = await _make_account(client)
    await client.post("/api/posts", json={"account_ids": [aid], "content": "Draft 1", "status": "draft"}, headers=CSRF)
    await client.post("/api/posts", json={"account_ids": [aid], "content": "Sched 1", "status": "draft", "scheduled_at": "2025-06-01T10:00:00"}, headers=CSRF)

    resp = await client.get("/api/posts?status=draft")
    assert len(resp.json()) == 1
    resp = await client.get("/api/posts?status=scheduled")
    assert len(resp.json()) == 1


@pytest.mark.asyncio
async def test_update_post(client):
    aid = await _make_account(client)
    resp = await client.post("/api/posts", json={"account_ids": [aid], "content": "Original"}, headers=CSRF)
    pid = resp.json()["id"]

    resp = await client.put(f"/api/posts/{pid}", json={"content": "Updated content"}, headers=CSRF)
    assert resp.status_code == 200
    assert resp.json()["content"] == "Updated content"


@pytest.mark.asyncio
async def test_delete_post(client):
    aid = await _make_account(client)
    resp = await client.post("/api/posts", json={"account_ids": [aid], "content": "Delete me"}, headers=CSRF)
    pid = resp.json()["id"]

    resp = await client.delete(f"/api/posts/{pid}", headers=CSRF)
    assert resp.status_code == 200

    resp = await client.get("/api/posts")
    assert len(resp.json()) == 0


@pytest.mark.asyncio
async def test_csv_export(client):
    aid = await _make_account(client)
    await client.post("/api/posts", json={"account_ids": [aid], "content": "Export test"}, headers=CSRF)
    resp = await client.get("/api/posts/export")
    assert resp.status_code == 200
    assert "text/csv" in resp.headers["content-type"]
    body = resp.text
    assert "Export test" in body


@pytest.mark.asyncio
async def test_content_too_long(client):
    aid = await _make_account(client)
    resp = await client.post("/api/posts", json={
        "account_ids": [aid], "content": "x" * 70000
    }, headers=CSRF)
    assert resp.status_code == 422


async def _make_browser_account(client):
    resp = await client.post("/api/accounts", json={
        "platform": "tiktok", "display_name": "BrowserAcct", "connection_mode": "browser"
    }, headers=CSRF)
    return resp.json()["id"]


@pytest.mark.asyncio
async def test_publish_browser_account_sets_ready(client):
    aid = await _make_browser_account(client)
    resp = await client.post("/api/posts", json={
        "account_ids": [aid], "content": "Browser post", "status": "draft"
    }, headers=CSRF)
    post_id = resp.json()["id"]
    pub = await client.post(f"/api/posts/{post_id}/publish", headers=CSRF)
    assert pub.status_code == 200
    assert pub.json()["status"] == "ready"
    assert "Ready" in pub.json()["publish_error"]


@pytest.mark.asyncio
async def test_mark_published(client):
    aid = await _make_browser_account(client)
    resp = await client.post("/api/posts", json={
        "account_ids": [aid], "content": "To mark published", "status": "draft"
    }, headers=CSRF)
    post_id = resp.json()["id"]
    await client.post(f"/api/posts/{post_id}/publish", headers=CSRF)
    mark = await client.post(f"/api/posts/{post_id}/mark-published", headers=CSRF)
    assert mark.status_code == 200
    assert mark.json()["status"] == "published"
    assert mark.json()["publish_error"] == ""


@pytest.mark.asyncio
async def test_mark_published_requires_csrf(client):
    aid = await _make_browser_account(client)
    resp = await client.post("/api/posts", json={
        "account_ids": [aid], "content": "No csrf", "status": "draft"
    }, headers=CSRF)
    post_id = resp.json()["id"]
    mark = await client.post(f"/api/posts/{post_id}/mark-published")
    assert mark.status_code == 403


@pytest.mark.asyncio
async def test_stage_post_returns_caption_and_status(client):
    aid = await _make_browser_account(client)
    resp = await client.post("/api/posts", json={
        "account_ids": [aid], "content": "Stage me #test", "status": "draft"
    }, headers=CSRF)
    post_id = resp.json()["id"]
    stage = await client.post(f"/api/posts/{post_id}/stage", json={}, headers=CSRF)
    assert stage.status_code == 200
    data = stage.json()
    assert data["status"] == "staged"
    assert data["caption"] == "Stage me #test"
    assert isinstance(data["media_paths"], list)
    assert isinstance(data["accounts_opened"], list)


@pytest.mark.asyncio
async def test_stage_post_requires_csrf(client):
    aid = await _make_browser_account(client)
    resp = await client.post("/api/posts", json={
        "account_ids": [aid], "content": "No csrf stage", "status": "draft"
    }, headers=CSRF)
    post_id = resp.json()["id"]
    stage = await client.post(f"/api/posts/{post_id}/stage", json={})
    assert stage.status_code == 403


@pytest.mark.asyncio
async def test_mark_published_triggers_evergreen_reschedule(client):
    aid = await _make_browser_account(client)
    resp = await client.post("/api/posts", json={
        "account_ids": [aid], "content": "Evergreen browser", "status": "draft",
        "evergreen": True, "evergreen_interval_days": 3,
    }, headers=CSRF)
    post_id = resp.json()["id"]
    await client.post(f"/api/posts/{post_id}/publish", headers=CSRF)
    mark = await client.post(f"/api/posts/{post_id}/mark-published", headers=CSRF)
    assert mark.status_code == 200
    assert mark.json()["status"] == "evergreen"
    assert mark.json()["scheduled_at"] is not None
