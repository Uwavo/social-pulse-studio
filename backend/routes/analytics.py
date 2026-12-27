from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.models.post import Post

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/summary")
async def summary(db: AsyncSession = Depends(get_db)):
    total = (await db.execute(select(func.count(Post.id)))).scalar() or 0
    published = (await db.execute(select(func.count(Post.id)).where(Post.status == "published"))).scalar() or 0
    scheduled = (await db.execute(select(func.count(Post.id)).where(Post.status == "scheduled"))).scalar() or 0
    drafts = (await db.execute(select(func.count(Post.id)).where(Post.status == "draft"))).scalar() or 0
    evergreen = (await db.execute(select(func.count(Post.id)).where(Post.status == "evergreen"))).scalar() or 0
    failed = (await db.execute(select(func.count(Post.id)).where(Post.status == "failed"))).scalar() or 0
    return {
        "total": total,
        "published": published,
        "scheduled": scheduled,
        "drafts": drafts,
        "evergreen": evergreen,
        "failed": failed,
    }
