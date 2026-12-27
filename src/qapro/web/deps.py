"""The gate as a dependency: a route declares the right it needs in its signature (IAM-042)."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Final

from fastapi import Request

from qapro.auth.csrf import csrf_ok, origin_ok
from qapro.auth.gate import NoSession, Principal, authenticate
from qapro.auth.rights import RIGHT_LABELS, Right, grants
from qapro.auth.sessions import COOKIE, CSRF_HEADER
from qapro.db import audit, audit_codes
from qapro.web.context import client_ip, ctx
from qapro.web.errors import CsrfRefused, NotAllowed, NotSignedIn

SAFE_METHODS: Final = frozenset({"GET", "HEAD"})
RIGHT_ATTRIBUTE: Final = "qapro_right"


def require(right: Right) -> Callable[[Request], Awaitable[Principal]]:
    async def gate(request: Request) -> Principal:
        c = ctx(request)
        now = c.clock()
        changes = request.method not in SAFE_METHODS
        # A change from another origin is refused before the session is read, so it neither keeps the
        # session alive (IAM-023) nor runs its re-check.
        if changes and not origin_ok(request.headers.get("origin"), c.settings.public_origin):
            raise CsrfRefused()
        result = await authenticate(c.engine, c.oidc, request.cookies.get(COOKIE), now=now)
        if isinstance(result, NoSession):
            raise NotSignedIn(result)
        if changes and not csrf_ok(
            header_token=request.headers.get(CSRF_HEADER),
            session_token=result.csrf_token,
            origin=request.headers.get("origin"),
            public_origin=c.settings.public_origin,
        ):
            raise CsrfRefused()
        if not grants(result.role, right):
            # The refusal keeps its audit row, in a transaction of its own (ARC-041).
            async with c.engine.begin() as conn:
                await audit.insert(
                    conn,
                    action=audit_codes.PAGE_REFUSED,
                    actor_member_id=result.member_id,
                    actor_name=result.name,
                    actor_role=result.role.value,
                    detail={"path": request.url.path[:200], "needs": RIGHT_LABELS[right]},
                    source_ip=client_ip(request),
                    at=now,
                )
            raise NotAllowed(result, f"This page needs {RIGHT_LABELS[right]}.")
        return result

    setattr(gate, RIGHT_ATTRIBUTE, right)
    gate.__name__ = f"require_{right.value}"
    return gate
