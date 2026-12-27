import os
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport

os.environ["TESTING"] = "1"

from backend.database import engine, Base, SessionLocal
from backend.app import app


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


CSRF = {"X-Requested-With": "XMLHttpRequest"}
