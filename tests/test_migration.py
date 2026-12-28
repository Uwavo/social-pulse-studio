"""Test that startup migration adds missing columns to legacy databases."""
import os
import sqlite3
import pytest
from unittest.mock import patch

import backend.app as app_mod


@pytest.mark.asyncio
async def test_legacy_db_without_launch_mode_migrates_cleanly(tmp_path):
    db_path = str(tmp_path / "legacy.db")
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE accounts (
            id VARCHAR(36) PRIMARY KEY,
            platform VARCHAR(20),
            display_name VARCHAR(100),
            username VARCHAR(100) DEFAULT '',
            connection_mode VARCHAR(10) DEFAULT 'browser',
            api_credentials_ref TEXT,
            avatar_url VARCHAR(500) DEFAULT '',
            active BOOLEAN DEFAULT 1
        )
    """)
    conn.execute("INSERT INTO accounts (id, platform, display_name) VALUES ('acc1', 'instagram', 'Test')")
    conn.commit()
    conn.close()

    db_url = f"sqlite+aiosqlite:///{db_path}"
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
    engine = create_async_engine(db_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    with patch.object(app_mod, "SessionLocal", session_factory):
        await app_mod._ensure_columns()

    conn = sqlite3.connect(db_path)
    cols = [row[1] for row in conn.execute("PRAGMA table_info(accounts)").fetchall()]
    assert "launch_mode" in cols

    row = conn.execute("SELECT launch_mode FROM accounts WHERE id = 'acc1'").fetchone()
    assert row[0] == "isolated"
    conn.close()
