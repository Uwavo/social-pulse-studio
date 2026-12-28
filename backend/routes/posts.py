import os
import csv
import io
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Header, UploadFile, File, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, field_validator
from backend.database import get_db
from backend.models.post import Post, STATUS_CHOICES
from backend.adapters import get_adapter
from backend.services.credentials import load_credentials

router = APIRouter(prefix="/api/posts", tags=["posts"])

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "uploads")
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".mp4"}
MAX_CONTENT_LENGTH = 65000


def _require_csrf(x_requested_with: str = Header(None)):
    if x_requested_with != "XMLHttpRequest":
        raise HTTPException(status_code=403, detail="Missing CSRF header")


class PostCreate(BaseModel):
    account_ids: list[str]
    content: str
    platform_overrides: dict | None = None
    status: str = "draft"
    scheduled_at: str | None = None
    evergreen: bool = False
    evergreen_interval_days: int = 7

    @field_validator("content")
    @classmethod
    def content_length(cls, v):
        if len(v) > MAX_CONTENT_LENGTH:
            raise ValueError(f"Content too long (max {MAX_CONTENT_LENGTH})")
        return v

    @field_validator("status")
    @classmethod
    def valid_status(cls, v):
        if v not in STATUS_CHOICES:
            raise ValueError(f"status must be one of {STATUS_CHOICES}")
        return v


class PostUpdate(BaseModel):
    content: str | None = None
    account_ids: list[str] | None = None
    platform_overrides: dict | None = None
    status: str | None = None
    scheduled_at: str | None = None
    evergreen: bool | None = None
    evergreen_interval_days: int | None = None


@router.get("")
async def list_posts(
    status: str | None = None,
    start: str | None = None,
    end: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Post).order_by(Post.created_at.desc())
    if status:
        stmt = stmt.where(Post.status == status)
    if start:
        stmt = stmt.where(Post.scheduled_at >= datetime.fromisoformat(start))
    if end:
        stmt = stmt.where(Post.scheduled_at <= datetime.fromisoformat(end))
    result = await db.execute(stmt)
    posts = result.scalars().all()
    return [_post_to_dict(p) for p in posts]


@router.get("/export")
async def export_csv(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).order_by(Post.created_at.desc()))
    posts = result.scalars().all()
    output = io.StringIO()
    output.write("\ufeff")
    writer = csv.writer(output)
    writer.writerow(["id", "status", "content", "account_ids", "scheduled_at", "published_at", "published_url"])
    for p in posts:
        writer.writerow([p.id, p.status, p.content[:200], p.account_ids, p.scheduled_at, p.published_at, p.published_url])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8-sig",
        headers={"Content-Disposition": "attachment; filename=socialpulse_export.csv"},
    )


@router.post("", dependencies=[Depends(_require_csrf)])
async def create_post(body: PostCreate, db: AsyncSession = Depends(get_db)):
    post = Post(
        account_ids=",".join(body.account_ids),
        content=body.content,
        platform_overrides=body.platform_overrides,
        status=body.status,
        evergreen=body.evergreen,
        evergreen_interval_days=body.evergreen_interval_days,
    )
    if body.scheduled_at:
        post.scheduled_at = datetime.fromisoformat(body.scheduled_at)
        if body.status == "draft":
            post.status = "scheduled"
    if body.evergreen:
        post.status = "evergreen"
    db.add(post)
    await db.commit()
    await db.refresh(post)
    return _post_to_dict(post)


@router.put("/{post_id}", dependencies=[Depends(_require_csrf)])
async def update_post(post_id: str, body: PostUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(404, "Post not found")
    if body.content is not None:
        if len(body.content) > MAX_CONTENT_LENGTH:
            raise HTTPException(400, "Content too long")
        post.content = body.content
    if body.account_ids is not None:
        post.account_ids = ",".join(body.account_ids)
    if body.platform_overrides is not None:
        post.platform_overrides = body.platform_overrides
    if body.status is not None:
        post.status = body.status
    if body.scheduled_at is not None:
        post.scheduled_at = datetime.fromisoformat(body.scheduled_at)
    if body.evergreen is not None:
        post.evergreen = body.evergreen
    if body.evergreen_interval_days is not None:
        post.evergreen_interval_days = body.evergreen_interval_days
    post.updated_at = datetime.utcnow()
    await db.commit()
    return _post_to_dict(post)


@router.delete("/{post_id}", dependencies=[Depends(_require_csrf)])
async def delete_post(post_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(404, "Post not found")
    await db.delete(post)
    await db.commit()
    return {"deleted": True}


@router.post("/{post_id}/publish", dependencies=[Depends(_require_csrf)])
async def publish_now(post_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(404, "Post not found")

    from backend.models.account import Account
    account_ids = [a.strip() for a in post.account_ids.split(",") if a.strip()]
    media = [m.strip() for m in post.media_paths.split(",") if m.strip()]
    urls, errors = [], []

    for aid in account_ids:
        acct_r = await db.execute(select(Account).where(Account.id == aid))
        acct = acct_r.scalar_one_or_none()
        if not acct:
            errors.append(f"Account {aid} not found")
            continue
        if acct.connection_mode == "browser":
            continue
        creds = load_credentials(aid) or {}
        adapter = get_adapter(acct.platform)
        overrides = post.platform_overrides or {}
        content = overrides.get(acct.platform, {}).get("content", post.content)
        r = await adapter.publish(content, media, creds)
        if r.success:
            urls.append(r.post_url)
        else:
            errors.append(r.error)

    from backend.models.account import Account as Acct2
    browser_ids = []
    for aid in account_ids:
        ar = await db.execute(select(Acct2).where(Acct2.id == aid))
        a = ar.scalar_one_or_none()
        if a and a.connection_mode == "browser":
            browser_ids.append(a.display_name)

    post.published_at = datetime.utcnow()
    post.published_url = ", ".join(urls)
    post.publish_error = "; ".join(errors)
    if urls:
        post.status = "published"
    elif browser_ids and not errors:
        post.status = "ready"
        post.publish_error = "Ready — open account browser and paste"
    elif browser_ids and errors:
        post.status = "ready"
        post.publish_error = "; ".join(errors) + "; browser accounts ready to post"
    else:
        post.status = "failed" if errors else "published"
    await db.commit()
    return _post_to_dict(post)


@router.post("/{post_id}/mark-published", dependencies=[Depends(_require_csrf)])
async def mark_published(post_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(404, "Post not found")
    post.status = "published"
    post.published_at = datetime.utcnow()
    post.publish_error = ""
    if post.evergreen:
        from datetime import timedelta
        post.status = "evergreen"
        post.scheduled_at = datetime.utcnow() + timedelta(days=post.evergreen_interval_days)
    await db.commit()
    return _post_to_dict(post)


class StageRequest(BaseModel):
    open_folder: bool = False


@router.post("/{post_id}/stage", dependencies=[Depends(_require_csrf)])
async def stage_post(post_id: str, body: StageRequest = StageRequest(), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(404, "Post not found")

    from backend.models.account import Account
    from backend.services.browser_launcher import launch_browser_session
    account_ids = [a.strip() for a in post.account_ids.split(",") if a.strip()]
    media = [m.strip() for m in post.media_paths.split(",") if m.strip()]
    accounts_opened = []

    for aid in account_ids:
        acct_r = await db.execute(select(Account).where(Account.id == aid))
        acct = acct_r.scalar_one_or_none()
        if not acct:
            continue
        try:
            await launch_browser_session(aid, acct.platform, mode=acct.launch_mode or "isolated")
            accounts_opened.append(acct.display_name)
        except Exception:
            pass

    if body.open_folder and media:
        upload_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "uploads")
        if os.path.isdir(upload_dir):
            try:
                os.startfile(upload_dir)
            except Exception:
                pass

    overrides = post.platform_overrides or {}
    caption = post.content
    if account_ids:
        acct_r = await db.execute(select(Account).where(Account.id == account_ids[0]))
        acct = acct_r.scalar_one_or_none()
        if acct and acct.platform in overrides:
            caption = overrides[acct.platform].get("content", caption)

    return {
        "status": "staged",
        "caption": caption,
        "media_paths": media,
        "accounts_opened": accounts_opened,
    }


@router.post("/upload", dependencies=[Depends(_require_csrf)])
async def upload_media(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"File type {ext} not allowed. Allowed: {ALLOWED_EXTENSIONS}")
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    import uuid
    filename = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(UPLOAD_DIR, filename)
    max_size = 50 * 1024 * 1024
    total = 0
    with open(path, "wb") as f:
        while True:
            chunk = await file.read(65536)
            if not chunk:
                break
            total += len(chunk)
            if total > max_size:
                f.close()
                os.remove(path)
                raise HTTPException(413, "File too large (max 50MB)")
            f.write(chunk)
    return {"filename": filename, "path": f"uploads/{filename}"}


def _post_to_dict(p: Post) -> dict:
    return {
        "id": p.id,
        "account_ids": [a for a in p.account_ids.split(",") if a],
        "content": p.content,
        "platform_overrides": p.platform_overrides,
        "media_paths": [m for m in p.media_paths.split(",") if m],
        "status": p.status,
        "scheduled_at": p.scheduled_at.isoformat() if p.scheduled_at else None,
        "published_at": p.published_at.isoformat() if p.published_at else None,
        "published_url": p.published_url,
        "publish_error": p.publish_error,
        "evergreen": p.evergreen,
        "evergreen_interval_days": p.evergreen_interval_days,
        "created_at": p.created_at.isoformat() if p.created_at else None,
    }
