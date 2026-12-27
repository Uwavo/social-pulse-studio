import os
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

os.environ["TESTING"] = "1"

# Use in-memory SQLite for unit tests — isolated from the on-disk DB the E2E server uses
_test_engine = create_async_engine("sqlite+aiosqlite://", echo=False)
_test_session_factory = async_sessionmaker(_test_engine, class_=AsyncSession, expire_on_commit=False)

from backend.database import Base
import backend.database as _db_mod
from backend.app import app

# Monkey-patch the app's DB engine/session to use our in-memory engine
_db_mod.engine = _test_engine
_db_mod.SessionLocal = _test_session_factory


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    async with _test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with _test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


CSRF = {"X-Requested-With": "XMLHttpRequest"}
