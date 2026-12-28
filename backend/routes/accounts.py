from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, field_validator
from backend.database import get_db
from backend.models.account import Account, PLATFORMS, CONNECTION_MODES
from backend.services.credentials import save_credentials, delete_credentials
from backend.services.browser_launcher import launch_browser_session, close_browser_session, get_open_sessions

router = APIRouter(prefix="/api/accounts", tags=["accounts"])


def _require_csrf(x_requested_with: str = Header(None)):
    if x_requested_with != "XMLHttpRequest":
        raise HTTPException(status_code=403, detail="Missing CSRF header")


class AccountCreate(BaseModel):
    platform: str
    display_name: str
    username: str = ""
    connection_mode: str = "browser"
    avatar_url: str = ""
    credentials: dict | None = None

    @field_validator("platform")
    @classmethod
    def valid_platform(cls, v):
        if v not in PLATFORMS:
            raise ValueError(f"platform must be one of {PLATFORMS}")
        return v

    @field_validator("connection_mode")
    @classmethod
    def valid_mode(cls, v):
        if v not in CONNECTION_MODES:
            raise ValueError(f"connection_mode must be one of {CONNECTION_MODES}")
        return v

    @field_validator("display_name")
    @classmethod
    def name_length(cls, v):
        if not v or len(v) > 100:
            raise ValueError("display_name must be 1-100 characters")
        return v


class AccountUpdate(BaseModel):
    display_name: str | None = None
    username: str | None = None
    connection_mode: str | None = None
    avatar_url: str | None = None
    credentials: dict | None = None
    active: bool | None = None
    launch_mode: str | None = None


@router.get("")
async def list_accounts(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Account).order_by(Account.platform))
    accounts = result.scalars().all()
    open_sessions = get_open_sessions()
    return [
        {
            "id": a.id, "platform": a.platform, "display_name": a.display_name,
            "username": a.username, "connection_mode": a.connection_mode,
            "avatar_url": a.avatar_url, "active": a.active,
            "browser_open": a.id in open_sessions,
            "launch_mode": a.launch_mode,
        }
        for a in accounts
    ]


@router.post("", dependencies=[Depends(_require_csrf)])
async def create_account(body: AccountCreate, db: AsyncSession = Depends(get_db)):
    acct = Account(
        platform=body.platform,
        display_name=body.display_name,
        username=body.username,
        connection_mode=body.connection_mode,
        avatar_url=body.avatar_url,
    )
    db.add(acct)
    await db.commit()
    await db.refresh(acct)
    if body.credentials and body.connection_mode == "api":
        save_credentials(acct.id, body.credentials)
    return {"id": acct.id, "platform": acct.platform, "display_name": acct.display_name}


@router.put("/{account_id}", dependencies=[Depends(_require_csrf)])
async def update_account(account_id: str, body: AccountUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Account).where(Account.id == account_id))
    acct = result.scalar_one_or_none()
    if not acct:
        raise HTTPException(404, "Account not found")
    for field in ("display_name", "username", "connection_mode", "avatar_url", "active", "launch_mode"):
        val = getattr(body, field)
        if val is not None:
            setattr(acct, field, val)
    if body.credentials:
        save_credentials(account_id, body.credentials)
    await db.commit()
    return {"id": acct.id, "updated": True}


@router.delete("/{account_id}", dependencies=[Depends(_require_csrf)])
async def delete_account(account_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Account).where(Account.id == account_id))
    acct = result.scalar_one_or_none()
    if not acct:
        raise HTTPException(404, "Account not found")
    await close_browser_session(account_id)
    delete_credentials(account_id)
    await db.delete(acct)
    await db.commit()
    return {"deleted": True}


@router.post("/{account_id}/launch", dependencies=[Depends(_require_csrf)])
async def launch_browser(account_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Account).where(Account.id == account_id))
    acct = result.scalar_one_or_none()
    if not acct:
        raise HTTPException(404, "Account not found")
    try:
        info = await launch_browser_session(account_id, acct.platform, mode=acct.launch_mode or "isolated")
    except Exception as e:
        raise HTTPException(500, detail=f"Browser launch failed: {e}")
    if info.get("status") == "error":
        raise HTTPException(500, detail=info.get("error", "Unknown browser launch error"))
    return info


@router.post("/{account_id}/close-browser", dependencies=[Depends(_require_csrf)])
async def close_browser(account_id: str):
    await close_browser_session(account_id)
    return {"closed": True}
