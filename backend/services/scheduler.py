import logging
from datetime import datetime, timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select
from backend.database import SessionLocal
from backend.models.post import Post
from backend.adapters import get_adapter
from backend.services.credentials import load_credentials

logger = logging.getLogger("socialpulse.scheduler")
scheduler = AsyncIOScheduler()


async def _publish_due_posts():
    async with SessionLocal() as db:
        try:
            now = datetime.utcnow()
            stmt = select(Post).where(Post.status == "scheduled", Post.scheduled_at <= now)
            result = await db.execute(stmt)
            posts = result.scalars().all()

            for post in posts:
                account_ids = [a.strip() for a in post.account_ids.split(",") if a.strip()]
                media = [m.strip() for m in post.media_paths.split(",") if m.strip()]

                all_ok = True
                urls = []
                errors = []
                has_browser = False

                for aid in account_ids:
                    from backend.models.account import Account
                    acct_result = await db.execute(select(Account).where(Account.id == aid))
                    acct = acct_result.scalar_one_or_none()
                    if not acct:
                        errors.append(f"Account {aid} not found")
                        all_ok = False
                        continue

                    if acct.connection_mode == "browser":
                        has_browser = True
                        continue

                    creds = load_credentials(aid) or {}
                    adapter = get_adapter(acct.platform)

                    overrides = post.platform_overrides or {}
                    content = overrides.get(acct.platform, {}).get("content", post.content)

                    pub_result = await adapter.publish(content, media, creds)
                    if pub_result.success:
                        urls.append(pub_result.post_url)
                    else:
                        errors.append(f"{acct.display_name}: {pub_result.error}")
                        all_ok = False

                post.published_url = ", ".join(urls)
                post.publish_error = "; ".join(errors)
                post.published_at = now

                if urls:
                    post.status = "published"
                elif has_browser and not errors:
                    post.status = "ready"
                    post.publish_error = "Ready — open account browser and paste"
                elif has_browser and errors:
                    post.status = "ready"
                    post.publish_error = "; ".join(errors) + "; browser accounts ready to post"
                elif all_ok and not errors:
                    post.status = "published"
                else:
                    post.status = "failed"

                if post.evergreen and post.status == "published":
                    post.status = "evergreen"
                    post.scheduled_at = now + timedelta(days=post.evergreen_interval_days)

                await db.commit()
                logger.info(f"Post {post.id}: status={post.status}")
        except Exception:
            logger.exception("Scheduler publish error")


def start_scheduler():
    scheduler.add_job(_publish_due_posts, "interval", seconds=30, id="publish_due", replace_existing=True, coalesce=True, max_instances=1)
    scheduler.start()
    logger.info("Scheduler started (30s interval)")
