"""Queries of the table member."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select, text, update
from sqlalchemy.engine import RowMapping
from sqlalchemy.ext.asyncio import AsyncConnection

from qapro.db.tables import member


@dataclass(frozen=True, slots=True)
class MemberRow:
    id: int
    idp_subject: str
    user_name: str
    full_name: str | None
    email: str | None
    role: str
    state: str
    first_sign_in_at: datetime
    last_sign_in_at: datetime
    ended_at: datetime | None
    ended_by_member_id: int | None

    @property
    def display_name(self) -> str:
        return self.full_name or self.user_name


def _row(m: RowMapping) -> MemberRow:
    return MemberRow(**{k: m[k] for k in MemberRow.__dataclass_fields__})


async def by_subject(conn: AsyncConnection, subject: str, *, lock: bool = False) -> MemberRow | None:
    q = select(member).where(member.c.idp_subject == subject)
    if lock:
        q = q.with_for_update()
    m = (await conn.execute(q)).mappings().first()
    return _row(m) if m else None


async def by_id(conn: AsyncConnection, member_id: int, *, lock: bool = False) -> MemberRow | None:
    q = select(member).where(member.c.id == member_id)
    if lock:
        q = q.with_for_update()
    m = (await conn.execute(q)).mappings().first()
    return _row(m) if m else None


async def insert(
    conn: AsyncConnection,
    *,
    subject: str,
    user_name: str,
    full_name: str | None,
    email: str | None,
    role: str,
    now: datetime,
) -> MemberRow:
    m = (
        (
            await conn.execute(
                member.insert()
                .values(
                    idp_subject=subject,
                    user_name=user_name,
                    full_name=full_name,
                    email=email,
                    role=role,
                    first_sign_in_at=now,
                    last_sign_in_at=now,
                )
                .returning(*member.c)
            )
        )
        .mappings()
        .one()
    )
    return _row(m)


async def record_sign_in(
    conn: AsyncConnection,
    member_id: int,
    *,
    user_name: str,
    full_name: str | None,
    email: str | None,
    now: datetime,
) -> None:
    await conn.execute(
        update(member)
        .where(member.c.id == member_id)
        .values(user_name=user_name, full_name=full_name, email=email, last_sign_in_at=now)
    )


async def set_role(conn: AsyncConnection, member_id: int, role: str) -> None:
    await conn.execute(update(member).where(member.c.id == member_id).values(role=role))


async def end_access(conn: AsyncConnection, member_id: int, *, by_member_id: int, now: datetime) -> bool:
    """End an active member's access. False when the member was not active."""
    result = await conn.execute(
        update(member)
        .where(member.c.id == member_id, member.c.state == "active")
        .values(state="ended", ended_at=now, ended_by_member_id=by_member_id)
        .returning(member.c.id)
    )
    return result.first() is not None


async def all_members(conn: AsyncConnection) -> list[MemberRow]:
    rows = (await conn.execute(select(member).order_by(member.c.last_sign_in_at.desc()))).mappings()
    return [_row(m) for m in rows]


async def lock_subject(conn: AsyncConnection, subject: str) -> None:
    """Keep two first sign-ins of one subject apart until the transaction ends."""
    await conn.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:s, 7310))"), {"s": subject})
