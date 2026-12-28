"""The one database engine of the process, and the start-up checks (ARC-020, ARC-022, DM-010)."""

from __future__ import annotations

from typing import Any

from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from qapro.db.tables import SCHEMA
from qapro.db.urls import sqlalchemy_url


class SchemaNotReady(Exception):
    """The database is not at the head of the migrations."""


def build_engine(url: str) -> AsyncEngine:
    engine = create_async_engine(
        sqlalchemy_url(url),
        pool_size=5,
        max_overflow=5,
        pool_pre_ping=True,
        pool_timeout=10,
    )
    event.listen(engine.sync_engine, "connect", _utc)
    return engine


def _utc(dbapi_connection: Any, _record: Any) -> None:
    """Every connection in UTC, whatever the server, the role or PGTZ says, so a time read back is UTC."""
    cursor = dbapi_connection.cursor()
    cursor.execute("SET TIME ZONE 'UTC'")
    cursor.close()
    dbapi_connection.commit()  # a SET inside a transaction that rolls back would be undone


async def ping(engine: AsyncEngine) -> None:
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))


async def schema_revision(engine: AsyncEngine) -> str | None:
    async with engine.connect() as conn:
        exists = await conn.execute(text("SELECT to_regclass(:t)"), {"t": f"{SCHEMA}.alembic_version"})
        if exists.scalar() is None:
            return None
        rev = await conn.execute(text(f"SELECT version_num FROM {SCHEMA}.alembic_version"))  # noqa: S608 - a constant
        value = rev.scalar()
        return str(value) if value is not None else None


async def check_schema(engine: AsyncEngine, head: str) -> None:
    """Compare the revision of the database with the head of the code (ARC-022)."""
    found = await schema_revision(engine)
    if found != head:
        raise SchemaNotReady(
            f"The database schema is at revision {found or 'none'}, and the code needs {head}. "
            "Run the migrations first."
        )
