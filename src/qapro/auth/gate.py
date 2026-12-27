"""The gate that every request with a session passes (IAM-043, IAM-044, IAM-021, IAM-024).

Cheapest and most absolute first: the session lives, the member exists and is active, the token still
carries a role, the session is still live when it is marked used, and at a re-check the member row
follows the token. The right itself is checked by the web layer with ``qapro.auth.rights.grants``,
against the role of the session's newest token.

No database connection waits on the provider (ARC-042): the re-check reads, calls, then writes.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from sqlalchemy.ext.asyncio import AsyncEngine

from qapro.auth import sessions as auth_sessions
from qapro.auth.oidc import OidcClient, ProviderUnavailable, SignInFailed
from qapro.auth.rights import Role, role_from_realm_roles
from qapro.db import audit, audit_codes, members
from qapro.db import sessions as db_sessions
from qapro.db.sessions import SessionRow

log = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class Principal:
    member_id: int
    name: str
    user_name: str
    role: Role
    csrf_token: str
    session_hash: str
    id_token: str | None


class NoSession(StrEnum):
    NONE = "none"  # no cookie, or a session that is revoked, expired or idle
    ENDED = "ended"  # the member's access ended
    NO_ROLE = "no_role"  # the token no longer carries a role of the portal
    RECHECK_FAILED = "recheck_failed"


async def _end(
    engine: AsyncEngine, s: SessionRow, *, now: datetime, code: str | None, name: str, role: str | None
) -> None:
    async with engine.begin() as conn:
        await db_sessions.revoke(conn, s.id, now=now)
        if code is not None:
            await audit.insert(
                conn,
                action=code,
                actor_member_id=s.member_id,
                actor_name=name,
                actor_role=role,
                subject_member_id=s.member_id,
                at=now,
            )


async def authenticate(
    engine: AsyncEngine,
    oidc: OidcClient,
    session_id: str | None,
    *,
    now: datetime,
) -> Principal | NoSession:
    h = auth_sessions.cookie_hash(session_id)
    if h is None:
        return NoSession.NONE

    async with engine.begin() as conn:
        s = await db_sessions.live(conn, h, now=now, idle=auth_sessions.IDLE)
        if s is None:
            return NoSession.NONE
        member = await members.by_id(conn, s.member_id)
        recheck_claimed = False
        if (
            member is not None
            and member.state == "active"
            and now - s.roles_checked_at >= auth_sessions.RECHECK
        ):
            recheck_claimed = await db_sessions.claim_recheck(
                conn, h, seen_checked_at=s.roles_checked_at, now=now
            )

    # 1. The member exists and the access has not ended.
    if member is None or member.state != "active":
        await _end(engine, s, now=now, code=None, name=s.user_name, role=None)
        return NoSession.ENDED

    roles = s.roles
    groups = s.groups
    refresh_token: str | None = None
    id_token: str | None = None

    # The re-check with the refresh token, every 10 minutes, outside any transaction.
    if recheck_claimed:
        if s.refresh_token is None:
            log.info("session ended: no refresh token for the re-check", extra={"member_id": s.member_id})
            await _end(engine, s, now=now, code=None, name=member.display_name, role=member.role)
            return NoSession.RECHECK_FAILED
        try:
            refreshed = await oidc.refresh(refresh_token=s.refresh_token, subject=s.idp_subject)
        except (SignInFailed, ProviderUnavailable) as exc:
            log.info(
                "session ended: the re-check failed (%s)",
                type(exc).__name__,
                extra={"member_id": s.member_id},
            )
            await _end(engine, s, now=now, code=None, name=member.display_name, role=member.role)
            return NoSession.RECHECK_FAILED
        roles = list(refreshed.grants.realm_roles)
        groups = list(refreshed.grants.groups)
        refresh_token = refreshed.refresh_token
        id_token = refreshed.id_token

    # 2. The token still carries a role of the portal.
    role = role_from_realm_roles(roles)
    if role is None:
        await _end(
            engine,
            s,
            now=now,
            code=audit_codes.SESSION_ENDED_NO_ROLE,
            name=member.display_name,
            role=member.role,
        )
        return NoSession.NO_ROLE

    async with engine.begin() as conn:
        # 3. The session is still live now: End access may have committed since the first read.
        if not await db_sessions.touch(conn, h, now=now):
            return NoSession.NONE
        if recheck_claimed:
            await db_sessions.record_recheck(
                conn, h, roles=roles, groups=groups, refresh_token=refresh_token, id_token=id_token, now=now
            )
            # 4. A re-check compares the role with the member row; a change is written and audited
            # (IAM-051). Between re-checks a session acts on its own token's role and writes nothing,
            # so two sessions with tokens of different ages never overwrite each other.
            if member.role != role.value:
                locked = await members.by_id(conn, member.id, lock=True)
                if locked is not None and locked.role != role.value:
                    await members.set_role(conn, member.id, role.value)
                    await audit.insert(
                        conn,
                        action=audit_codes.ROLE_CHANGED,
                        actor_member_id=None,
                        actor_name="The portal",
                        actor_role=None,
                        subject_member_id=member.id,
                        detail={"old": locked.role, "new": role.value},
                        at=now,
                    )

    return Principal(
        member_id=member.id,
        name=member.display_name,
        user_name=member.user_name,
        role=role,
        csrf_token=s.csrf_token,
        session_hash=h,
        id_token=id_token or s.id_token,
    )
