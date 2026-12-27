"""My work (empty in slice 1) and How it works (UX-020, UX-025)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from qapro.auth.gate import Principal
from qapro.auth.rights import GROUPS, ROLE_LABELS, Right
from qapro.web.context import ctx
from qapro.web.deps import require

router = APIRouter()


@router.get("/my-work")
async def my_work(
    request: Request, principal: Annotated[Principal, Depends(require(Right.EXECUTE))]
) -> HTMLResponse:
    return ctx(request).renderer.page(request, "my_work.html", principal, active="my_work")


@router.get("/guide")
async def guide(
    request: Request, principal: Annotated[Principal, Depends(require(Right.SIGNED_IN))]
) -> HTMLResponse:
    groups = [(ROLE_LABELS[role].lower(), group) for role, group in GROUPS.items()]
    return ctx(request).renderer.page(request, "guide.html", principal, active="guide", groups=groups)
