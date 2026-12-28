"""What happens after the provider's checks passed: the member, the audit and the session.

IAM-006: the member is created or updated before the session is issued, in one transaction with
their audit rows. A refusal commits its audit row too (IAM-061, ARC-041).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from sqlalchemy.ext.asyncio import AsyncEngine

from qapro.auth import sessions as auth_sessions
from qapro.auth.oidc import OTP_AMR, SignInResult
from qapro.auth.rights import role_from_realm_roles
from qapro.db import audit, audit_codes, members
from qapro.db import sessions as db_sessions


class Refusal(StrEnum):
    ENDED = "ended"
    NO_ROLE = "no_role"
    SECOND_FACTOR = "second_factor"


@dataclass(frozen=True, slots=True)
class SignedIn:
    session_id: str
    member_id: int


@dataclass(frozen=True, slots=True)
class Refused:
    reason: Refusal


async def complete_sign_in(
    engine: AsyncEngine,
    result: SignInResult,
    *,
    require_otp: bool,
    now: datetime,
    user_agent: str | None,
    source_ip: str | None,
) -> SignedIn | Refused:
    identity = result.identity
    role = role_from_realm_roles(result.grants.realm_roles)

    async with engine.begin() as conn:
        await members.lock_subject(conn, identity.subject)
        member = await members.by_subject(conn, identity.subject, lock=True)
        actor_id = member.id if member else None
        actor_name = (member.display_name if member else None) or identity.full_name or identity.user_name
        actor_role = member.role if member else None

        if member is not None and member.state == "ended":
            # IAM-053: an ended member cannot sign in; the attempt is audited.
            await audit.insert(
                conn,
                action=audit_codes.SIGN_IN_REFUSED_ENDED,
                actor_member_id=actor_id,
                actor_name=actor_name,
                actor_role=actor_role,
                subject_member_id=actor_id,
                source_ip=source_ip,
                at=now,
            )
            return Refused(Refusal.ENDED)

        if role is None:
            await audit.insert(
                conn,
                action=audit_codes.SIGN_IN_REFUSED_NO_ROLE,
                actor_member_id=actor_id,
                actor_name=actor_name,
                actor_role=actor_role,
                subject_member_id=actor_id,
                detail={"user_name": identity.user_name},
                source_ip=source_ip,
                at=now,
            )
            return Refused(Refusal.NO_ROLE)

        if require_otp and OTP_AMR not in identity.amr:
            # IAM-005: a first sign-in that enrols the code, or a reset by mail, ends without it.
            await audit.insert(
                conn,
                action=audit_codes.SIGN_IN_REFUSED_SECOND_FACTOR,
                actor_member_id=actor_id,
                actor_name=actor_name,
                actor_role=actor_role,
                subject_member_id=actor_id,
                detail={"user_name": identity.user_name},
                source_ip=source_ip,
                at=now,
            )
            return Refused(Refusal.SECOND_FACTOR)

        if member is None:
            member = await members.insert(
                conn,
                subject=identity.subject,
                user_name=identity.user_name,
                full_name=identity.full_name,
                email=identity.email,
                role=role.value,
                now=now,
            )
            await audit.insert(
                conn,
                action=audit_codes.MEMBER_CREATED,
                actor_member_id=member.id,
                actor_name=member.display_name,
                actor_role=member.role,
                subject_member_id=member.id,
                detail={"role": role.value},
                source_ip=source_ip,
                at=now,
            )
        else:
            await members.record_sign_in(
                conn,
                member.id,
                user_name=identity.user_name,
                full_name=identity.full_name,
                email=identity.email,
                now=now,
            )
            if member.role != role.value:
                # IAM-051: the member row follows the token; the change is audited.
                await members.set_role(conn, member.id, role.value)
                await audit.insert(
                    conn,
                    action=audit_codes.ROLE_CHANGED,
                    actor_member_id=None,
                    actor_name="The portal",
                    actor_role=None,
                    subject_member_id=member.id,
                    detail={"old": member.role, "new": role.value},
                    source_ip=source_ip,
                    at=now,
                )

        session_id = auth_sessions.new_session_id()
        await db_sessions.insert(
            conn,
            session_hash=auth_sessions.session_hash(session_id),
            member_id=member.id,
            subject=identity.subject,
            user_name=identity.user_name,
            roles=list(result.grants.realm_roles),
            groups=list(result.grants.groups),
            csrf_token=auth_sessions.new_csrf_token(),
            id_token=result.id_token,
            refresh_token=result.refresh_token,
            now=now,
            expires_at=now + auth_sessions.ABSOLUTE,
            user_agent=(user_agent or "")[:500] or None,
            source_ip=source_ip,
        )
        await audit.insert(
            conn,
            action=audit_codes.SIGNED_IN,
            actor_member_id=member.id,
            actor_name=identity.full_name or identity.user_name,
            actor_role=role.value,
            subject_member_id=member.id,
            source_ip=source_ip,
            at=now,
        )
        return SignedIn(session_id=session_id, member_id=member.id)
