"""Rules about members: ending the access of a tester (IAM-052 as changed for TQPro, IAM-053)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Final

from sqlalchemy.ext.asyncio import AsyncEngine

from qapro.db import audit, audit_codes, members, sessions

# A test lead or an administrator may end the access of any tester (spec-changes, section 2).
ENDABLE_ROLES: Final = frozenset({"tester"})


@dataclass(frozen=True, slots=True)
class Actor:
    member_id: int
    name: str
    role: str


class EndAccessRefused(Exception):
    """A sentence that says what to change (UX-013)."""

    def __init__(self, sentence: str) -> None:
        self.sentence = sentence
        super().__init__(sentence)


async def end_access(
    engine: AsyncEngine, actor: Actor, target_id: int, *, now: datetime, source_ip: str | None
) -> str:
    """End the access of an active tester and every session of theirs. Returns the member's name."""
    async with engine.begin() as conn:
        target = await members.by_id(conn, target_id, lock=True)
        if target is None:
            raise EndAccessRefused("This member does not exist.")
        if target.id == actor.member_id:
            raise EndAccessRefused("You cannot end your own access.")
        if target.state != "active":
            raise EndAccessRefused(f"The access of {target.display_name} has already ended.")
        if target.role not in ENDABLE_ROLES:
            raise EndAccessRefused(
                "Only the access of a tester can be ended here. Ask the administrator of the sign-in service."
            )
        await members.end_access(conn, target.id, by_member_id=actor.member_id, now=now)
        ended = await sessions.revoke_member(conn, target.id, now=now)
        await audit.insert(
            conn,
            action=audit_codes.ACCESS_ENDED,
            actor_member_id=actor.member_id,
            actor_name=actor.name,
            actor_role=actor.role,
            subject_member_id=target.id,
            detail={"sessions_ended": ended},
            source_ip=source_ip,
            at=now,
        )
        return target.display_name
