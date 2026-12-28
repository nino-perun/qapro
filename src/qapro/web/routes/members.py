"""Members and audit (IAM-052 to IAM-056, IAM-064)."""

from __future__ import annotations

from datetime import date
from typing import Annotated, Final

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse

from qapro.auth.gate import Principal
from qapro.auth.rights import GROUPS, ROLE_LABELS, Right, grants
from qapro.db import audit, members
from qapro.db.audit_codes import AREAS
from qapro.domain.audit import AREA_LABELS, sentence
from qapro.domain.members import ENDABLE_ROLES, Actor, EndAccessRefused, end_access
from qapro.web.context import client_ip, ctx
from qapro.web.deps import require
from qapro.web.errors import Refused

router = APIRouter()

AUDIT_PAGE_ROWS: Final = 200
LATEST_ON_MEMBERS: Final = 6


def _rows(entries: list[audit.AuditEntry]) -> list[dict[str, object]]:
    return [
        {"at": e.at, "actor": e.actor_name, "sentence": sentence(e.action, e.detail, e.subject_name)}
        for e in entries
    ]


@router.get("/members")
async def members_page(
    request: Request, principal: Annotated[Principal, Depends(require(Right.END_ACCESS))]
) -> HTMLResponse:
    c = ctx(request)
    async with c.engine.connect() as conn:
        rows = await members.all_members(conn)
        latest = (
            await audit.newest(conn, limit=LATEST_ON_MEMBERS)
            if grants(principal.role, Right.READ_AUDIT)
            else None
        )
    names = {m.id: m.display_name for m in rows}
    listed = [
        {
            "member": m,
            "ended_by": names.get(m.ended_by_member_id) if m.ended_by_member_id else None,
            "can_end": m.state == "active" and m.role in ENDABLE_ROLES and m.id != principal.member_id,
        }
        for m in rows
    ]
    groups = [(ROLE_LABELS[role].lower(), group) for role, group in GROUPS.items()]
    return c.renderer.page(
        request,
        "members.html",
        principal,
        active="members",
        members=listed,
        latest=_rows(latest) if latest is not None else None,
        groups=groups,
    )


@router.post("/members/{member_id}/end-access")
async def end_member_access(
    request: Request, member_id: int, principal: Annotated[Principal, Depends(require(Right.END_ACCESS))]
) -> JSONResponse:
    c = ctx(request)
    try:
        name = await end_access(
            c.engine,
            Actor(member_id=principal.member_id, name=principal.name, role=principal.role.value),
            member_id,
            now=c.clock(),
            source_ip=client_ip(request),
        )
    except EndAccessRefused as exc:
        raise Refused(exc.sentence) from None
    return JSONResponse({"detail": f"The access of {name} has ended."})


@router.get("/audit")
async def audit_page(
    request: Request,
    principal: Annotated[Principal, Depends(require(Right.READ_AUDIT))],
    member: str = "",
    area: str = "",
    day: str = "",
) -> HTMLResponse:
    c = ctx(request)
    # ASCII digits only: str.isdigit accepts digits such as '²' that int() refuses; 18 digits fit a bigint.
    member_id = int(member) if member.isascii() and member.isdigit() and len(member) <= 18 else None
    actions = AREAS.get(area)
    try:
        chosen_day = date.fromisoformat(day) if day else None
    except ValueError:
        chosen_day = None
    async with c.engine.connect() as conn:
        everyone = await members.all_members(conn)
        entries = await audit.newest(
            conn, limit=AUDIT_PAGE_ROWS, member_id=member_id, actions=actions, day=chosen_day
        )
    return c.renderer.page(
        request,
        "audit.html",
        principal,
        active="members",
        rows=_rows(entries),
        everyone=sorted(everyone, key=lambda m: m.display_name.lower()),
        areas=list(AREA_LABELS.items()),
        chosen_member=member_id,
        chosen_area=area if actions else "",
        chosen_day=chosen_day.isoformat() if chosen_day else "",
        limit=AUDIT_PAGE_ROWS,
    )
