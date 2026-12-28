from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, field_validator
from backend.database import get_db
from backend.models.profile import Profile
from backend.models.account import Account
from backend.models.post import Post

router = APIRouter(prefix="/api/profile", tags=["profile"])


def _require_csrf(x_requested_with: str = Header(None)):
    if x_requested_with != "XMLHttpRequest":
        raise HTTPException(403, "Missing CSRF header")


class ProfileUpdate(BaseModel):
    display_name: str = ""
    studio_handle: str = "Uwavo"
    bio: str = ""
    timezone: str = "Europe/London"
    default_niche: str = ""

    @field_validator("display_name", "studio_handle", "bio", "timezone", "default_niche")
    @classmethod
    def max_length(cls, v, info):
        limits = {"display_name": 100, "studio_handle": 50, "bio": 500, "timezone": 50, "default_niche": 100}
        mx = limits.get(info.field_name, 500)
        if len(v) > mx:
            raise ValueError(f"{info.field_name} must be {mx} chars or less")
        return v


async def _get_or_create_profile(db: AsyncSession) -> Profile:
    result = await db.execute(select(Profile).where(Profile.id == 1))
    profile = result.scalar_one_or_none()
    if not profile:
        profile = Profile(id=1)
        db.add(profile)
        await db.commit()
        await db.refresh(profile)
    return profile


def _profile_dict(p: Profile) -> dict:
    return {
        "display_name": p.display_name,
        "studio_handle": p.studio_handle,
        "bio": p.bio,
        "timezone": p.timezone,
        "default_niche": p.default_niche,
    }


@router.get("")
async def get_profile(db: AsyncSession = Depends(get_db)):
    profile = await _get_or_create_profile(db)
    account_count = (await db.execute(select(func.count(Account.id)))).scalar() or 0
    scheduled = (await db.execute(select(func.count(Post.id)).where(Post.status == "scheduled"))).scalar() or 0
    published = (await db.execute(select(func.count(Post.id)).where(Post.status == "published"))).scalar() or 0
    evergreen = (await db.execute(select(func.count(Post.id)).where(Post.evergreen == True))).scalar() or 0
    return {
        **_profile_dict(profile),
        "stats": {
            "connected_accounts": account_count,
            "scheduled_posts": scheduled,
            "published_posts": published,
            "evergreen_queue": evergreen,
            "storage": "127.0.0.1:1313 — Local & Encrypted",
        },
    }


@router.put("", dependencies=[Depends(_require_csrf)])
async def update_profile(body: ProfileUpdate, db: AsyncSession = Depends(get_db)):
    profile = await _get_or_create_profile(db)
    for field, value in body.model_dump().items():
        setattr(profile, field, value)
    await db.commit()
    await db.refresh(profile)
    return _profile_dict(profile)
