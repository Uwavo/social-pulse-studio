import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backend.database import init_db, SessionLocal
from backend.services.scheduler import start_scheduler
from backend.routes.accounts import router as accounts_router
from backend.routes.posts import router as posts_router
from backend.routes.helpers import router as helpers_router
from backend.routes.analytics import router as analytics_router
from backend.routes.profile import router as profile_router

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend", "dist")
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "uploads")


_MIGRATIONS = [
    ("accounts", "launch_mode", "VARCHAR(20)", "'isolated'"),
]


async def _ensure_columns():
    from sqlalchemy import text
    async with SessionLocal() as db:
        for table, col, col_type, default in _MIGRATIONS:
            rows = (await db.execute(text(f"PRAGMA table_info({table})"))).fetchall()
            existing = {r[1] for r in rows}
            if col not in existing:
                await db.execute(text(f"ALTER TABLE {table} ADD COLUMN {col} {col_type} DEFAULT {default}"))
        await db.execute(text("UPDATE accounts SET launch_mode = 'isolated' WHERE launch_mode = 'fast_tab' OR launch_mode IS NULL"))
        await db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await _ensure_columns()
    start_scheduler()
    yield


app = FastAPI(title="SocialPulse Studio", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:1313"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(accounts_router)
app.include_router(posts_router)
app.include_router(helpers_router)
app.include_router(analytics_router)
app.include_router(profile_router)

os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

if os.path.isdir(FRONTEND_DIR):
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIR, "assets")), name="assets")

    _frontend_root = os.path.realpath(FRONTEND_DIR)

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = os.path.realpath(os.path.join(_frontend_root, full_path))
        if not file_path.startswith(_frontend_root + os.sep) and file_path != _frontend_root:
            return FileResponse(os.path.join(_frontend_root, "index.html"))
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(_frontend_root, "index.html"))
