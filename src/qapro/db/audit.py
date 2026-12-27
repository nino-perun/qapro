"""Queries of the table audit_row. Written once: insert and read only (IAM-060)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncConnection

from qapro.db.tables import audit_row, member


@dataclass(frozen=True, slots=True)
class AuditEntry:
    id: int
    at: datetime
    actor_member_id: int | None
    actor_name: str
    actor_role: str | None
    action: str
    subject_member_id: int | None
    subject_name: str | None
    detail: Mapping[str, Any]


async def insert(
    conn: AsyncConnection,
    *,
    action: str,
    actor_member_id: int | None,
    actor_name: str,
    actor_role: str | None,
    subject_member_id: int | None = None,
    detail: Mapping[str, Any] | None = None,
    source_ip: str | None = None,
    at: datetime | None = None,
) -> None:
    values: dict[str, Any] = {
        "action": action,
        "actor_member_id": actor_member_id,
        "actor_name": actor_name,
        "actor_role": actor_role,
        "subject_member_id": subject_member_id,
        "detail": dict(detail or {}),
        "source_ip": source_ip,
    }
    if at is not None:
        values["at"] = at
    await conn.execute(audit_row.insert().values(**values))


async def newest(
    conn: AsyncConnection,
    *,
    limit: int,
    member_id: int | None = None,
    actions: Sequence[str] | None = None,
    day: date | None = None,
) -> list[AuditEntry]:
    subject = member.alias("subject")
    q = (
        select(
            audit_row.c.id,
            audit_row.c.at,
            audit_row.c.actor_member_id,
            audit_row.c.actor_name,
            audit_row.c.actor_role,
            audit_row.c.action,
            audit_row.c.subject_member_id,
            subject.c.full_name.label("subject_full_name"),
            subject.c.user_name.label("subject_user_name"),
            audit_row.c.detail,
        )
        .select_from(audit_row.outerjoin(subject, subject.c.id == audit_row.c.subject_member_id))
        .order_by(audit_row.c.at.desc(), audit_row.c.id.desc())
        .limit(limit)
    )
    if member_id is not None:
        q = q.where((audit_row.c.actor_member_id == member_id) | (audit_row.c.subject_member_id == member_id))
    if actions is not None:
        q = q.where(audit_row.c.action.in_(list(actions)))
    if day is not None:
        start = datetime.combine(day, time.min, tzinfo=UTC)
        q = q.where(audit_row.c.at >= start, audit_row.c.at < start + timedelta(days=1))
    rows = (await conn.execute(q)).mappings()
    return [
        AuditEntry(
            id=r["id"],
            at=r["at"],
            actor_member_id=r["actor_member_id"],
            actor_name=r["actor_name"],
            actor_role=r["actor_role"],
            action=r["action"],
            subject_member_id=r["subject_member_id"],
            subject_name=r["subject_full_name"] or r["subject_user_name"],
            detail=r["detail"],
        )
        for r in rows
    ]
