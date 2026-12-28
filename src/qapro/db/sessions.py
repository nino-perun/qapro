"""Queries of the table web_session. Expiry is part of the query that reads (IAM-021)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import func, select, update
from sqlalchemy.engine import RowMapping
from sqlalchemy.ext.asyncio import AsyncConnection

from qapro.db.tables import web_session


@dataclass(frozen=True, slots=True)
class SessionRow:
    id: str
    member_id: int
    idp_subject: str
    user_name: str
    roles: list[str]
    groups: list[str]
    csrf_token: str
    id_token: str | None
    refresh_token: str | None
    created_at: datetime
    last_seen_at: datetime
    roles_checked_at: datetime
    expires_at: datetime


def _row(m: RowMapping) -> SessionRow:
    return SessionRow(**{k: m[k] for k in SessionRow.__dataclass_fields__})


async def insert(
    conn: AsyncConnection,
    *,
    session_hash: str,
    member_id: int,
    subject: str,
    user_name: str,
    roles: list[str],
    groups: list[str],
    csrf_token: str,
    id_token: str | None,
    refresh_token: str | None,
    now: datetime,
    expires_at: datetime,
    user_agent: str | None,
    source_ip: str | None,
) -> None:
    await conn.execute(
        web_session.insert().values(
            id=session_hash,
            member_id=member_id,
            idp_subject=subject,
            user_name=user_name,
            roles=roles,
            groups=groups,
            csrf_token=csrf_token,
            id_token=id_token,
            refresh_token=refresh_token,
            created_at=now,
            last_seen_at=now,
            roles_checked_at=now,
            expires_at=expires_at,
            user_agent=user_agent,
            source_ip=source_ip,
        )
    )


async def live(
    conn: AsyncConnection, session_hash: str, *, now: datetime, idle: timedelta
) -> SessionRow | None:
    """The session if it is neither revoked, past its absolute end, nor idle too long."""
    q = select(web_session).where(
        web_session.c.id == session_hash,
        web_session.c.revoked_at.is_(None),
        web_session.c.expires_at > now,
        web_session.c.last_seen_at > now - idle,
    )
    m = (await conn.execute(q)).mappings().first()
    return _row(m) if m else None


async def find(conn: AsyncConnection, session_hash: str) -> SessionRow | None:
    """The session whatever its state: sign-out also ends a session that is idle or revoked."""
    m = (await conn.execute(select(web_session).where(web_session.c.id == session_hash))).mappings().first()
    return _row(m) if m else None


async def touch(conn: AsyncConnection, session_hash: str, *, now: datetime) -> bool:
    """Mark the session used. False when it was revoked meanwhile, such as by End access (IAM-052).

    The UPDATE waits for a transaction that is revoking the row, then sees the revocation.
    """
    result = await conn.execute(
        update(web_session)
        .where(
            web_session.c.id == session_hash,
            web_session.c.revoked_at.is_(None),
            web_session.c.expires_at > now,
        )
        .values(last_seen_at=func.greatest(web_session.c.last_seen_at, now))
        .returning(web_session.c.id)
    )
    return result.first() is not None


async def record_recheck(
    conn: AsyncConnection,
    session_hash: str,
    *,
    roles: list[str],
    groups: list[str],
    refresh_token: str | None,
    id_token: str | None,
    now: datetime,
) -> None:
    values: dict[str, object] = {"roles": roles, "groups": groups, "roles_checked_at": now}
    if refresh_token is not None:  # keep the newest refresh token the provider sent (IAM-021)
        values["refresh_token"] = refresh_token
    if id_token is not None:
        values["id_token"] = id_token
    await conn.execute(update(web_session).where(web_session.c.id == session_hash).values(**values))


async def revoke(conn: AsyncConnection, session_hash: str, *, now: datetime) -> bool:
    """End the session. False when it had already ended."""
    result = await conn.execute(
        update(web_session)
        .where(web_session.c.id == session_hash, web_session.c.revoked_at.is_(None))
        .values(revoked_at=now)
        .returning(web_session.c.id)
    )
    return result.first() is not None


async def revoke_member(conn: AsyncConnection, member_id: int, *, now: datetime) -> int:
    result = await conn.execute(
        update(web_session)
        .where(web_session.c.member_id == member_id, web_session.c.revoked_at.is_(None))
        .values(revoked_at=now)
        .returning(web_session.c.id)
    )
    return len(result.all())


async def claim_recheck(
    conn: AsyncConnection, session_hash: str, *, seen_checked_at: datetime, now: datetime
) -> bool:
    """Claim the role re-check of a session, so only one request at a time refreshes it."""
    result = await conn.execute(
        update(web_session)
        .where(web_session.c.id == session_hash, web_session.c.roles_checked_at == seen_checked_at)
        .values(roles_checked_at=now)
        .returning(web_session.c.id)
    )
    return result.first() is not None
