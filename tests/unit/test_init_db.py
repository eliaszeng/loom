"""Tests for the database initialization script."""

import asyncio
from pathlib import Path

import pytest

from loom.data.db.connection import Database


@pytest.mark.asyncio
async def test_init_db_creates_tables(tmp_path: Path) -> None:
    """init_db creates all expected tables in the database."""
    db_path = tmp_path / "test.db"
    db_url = f"sqlite+aiosqlite:///{db_path.as_posix()}"
    db = Database(db_url)

    try:
        await db.init_db()

        # Verify tables exist by querying sqlite_master
        import sqlite3

        conn = sqlite3.connect(str(db_path))
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        tables = {row[0] for row in cursor.fetchall()}
        conn.close()

        expected = {
            "raw_events",
            "extracted_facts",
            "hypotheses",
            "hypothesis_signals",
            "audit_records",
        }
        assert expected.issubset(tables), f"Missing tables: {expected - tables}"
    finally:
        await db.close()


@pytest.mark.asyncio
async def test_init_db_idempotent(tmp_path: Path) -> None:
    """Running init_db twice does not error (idempotent)."""
    db_path = tmp_path / "test.db"
    db_url = f"sqlite+aiosqlite:///{db_path.as_posix()}"
    db = Database(db_url)

    try:
        await db.init_db()
        await db.init_db()  # Should not raise
    finally:
        await db.close()
