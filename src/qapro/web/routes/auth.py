"""Sign-in, sign-out and the keep-alive ping (IAM-001 to IAM-008, IAM-023)."""

from __future__ import annotations

import logging
import secrets
from typing import Annotated, Final

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, RedirectResponse, Response

from qapro.auth import sessions as auth_sessions
from qapro.auth.csrf import csrf_ok, origin_ok
from qapro.auth.gate import Principal, authenticate
from qapro.auth.oidc import ProviderUnavailable, SignInFailed, new_pkce
from qapro.auth.rights import Right
from qapro.auth.signin import Refusal, Refused, complete_sign_in
from qapro.auth.signing import FLOW_MAX_AGE_SECONDS, SignInFlow, read_flow, safe_next_path, sign_flow
from qapro.db import audit, audit_codes, members
from qapro.db import sessions as db_sessions
from qapro.web.context import client_ip, ctx
from qapro.web.deps import require
from qapro.web.errors import CsrfRefused
from qapro.web.nav import home_for

log = logging.getLogger(__name__)
router = APIRouter()

# IAM-007: no page says why a sign-in failed, except these two, and the request for one more sign-in.
FAILED: Final = "The sign-in did not work. Try again."
REFUSALS: Final[dict[Refusal, str]] = {
    Refusal.ENDED: "Your access to the portal has ended. Ask your test lead.",
    Refusal.NO_ROLE: "Your account has no role in the portal. Ask your test lead.",
    Refusal.SECOND_FACTOR: "Sign in once more, with your one-time code.",
}


SIGN_IN: Final = "/auth/login"


def _cookie_args(request: Request) -> dict[str, object]:
    return {"httponly": True, "secure": ctx(request).settings.secure_cookies, "samesite": "lax"}


@router.get("/")
async def root(request: Request) -> Response:
    """The sign-in page, or the member's home when a session lives."""
    c = ctx(request)
    result = await authenticate(c.engine, c.oidc, request.cookies.get(auth_sessions.COOKIE), now=c.clock())
    if isinstance(result, Principal):
        return RedirectResponse(home_for(result.role), status_code=303)
    response = c.renderer.bare(request, "sign_in.html", sentence=None)
    response.delete_cookie(auth_sessions.COOKIE, path="/")
    return response


@router.get("/auth/login")
async def login(request: Request, next: str | None = None, fresh: bool = False) -> Response:
    """To the provider. ``fresh`` asks for a new sign-in, after a refusal for the one-time code."""
    c = ctx(request)
    pkce = new_pkce()
    flow = SignInFlow(
        state=secrets.token_urlsafe(32),
        nonce=secrets.token_urlsafe(32),
        verifier=pkce.verifier,
        next_path=safe_next_path(next),
        issued_at=int(c.clock().timestamp()),
    )
    try:
        target = c.oidc.authorization_url(
            state=flow.state, nonce=flow.nonce, challenge=pkce.challenge, fresh=fresh
        )
    except ProviderUnavailable:
        return c.renderer.bare(request, "sign_in.html", status_code=503, sentence=FAILED)
    response = RedirectResponse(target, status_code=303)
    response.set_cookie(
        auth_sessions.FLOW_COOKIE,
        sign_flow(flow, c.settings.session_secret.reveal()),
        max_age=FLOW_MAX_AGE_SECONDS,
        path="/auth",
        **_cookie_args(request),  # type: ignore[arg-type]
    )
    return response


@router.get("/auth/callback")
async def callback(
    request: Request, code: str | None = None, state: str | None = None, error: str | None = None
) -> Response:
    c = ctx(request)
    now = c.clock()
    raw = request.cookies.get(auth_sessions.FLOW_COOKIE)
    flow = read_flow(raw, c.settings.session_secret.reveal(), now=int(now.timestamp())) if raw else None

    def failed(reason: str) -> Response:
        log.info("sign-in failed: %s", reason, extra={"route": "/auth/callback"})
        response = c.renderer.bare(request, "sign_in.html", status_code=400, sentence=FAILED)
        response.delete_cookie(auth_sessions.FLOW_COOKIE, path="/auth")
        return response

    if error is not None:
        return failed(f"the provider sent the error {error[:60]!r}")
    if flow is None:
        return failed("the sign-in cookie is missing, broken or older than 10 minutes")
    if not code or not state or not secrets.compare_digest(state, flow.state):
        return failed("the state does not match the sign-in cookie")
    try:
        result = await c.oidc.finish_sign_in(code=code, verifier=flow.verifier, nonce=flow.nonce)
    except SignInFailed as exc:
        return failed(exc.reason)
    except ProviderUnavailable as exc:
        return failed(str(exc))

    outcome = await complete_sign_in(
        c.engine,
        result,
        require_otp=c.settings.oidc_second_factor == "otp",
        now=now,
        user_agent=request.headers.get("user-agent"),
        source_ip=client_ip(request),
    )
    if isinstance(outcome, Refused):
        log.info("sign-in refused: %s", outcome.reason.value, extra={"route": "/auth/callback"})
        # After a sign-in without the one-time code, the next one must not come from the provider's
        # cookie, or it lacks the code again and the refusal repeats.
        again = "/auth/login?fresh=1" if outcome.reason is Refusal.SECOND_FACTOR else SIGN_IN
        response = c.renderer.bare(
            request, "sign_in.html", status_code=403, sentence=REFUSALS[outcome.reason], sign_in_url=again
        )
        response.delete_cookie(auth_sessions.FLOW_COOKIE, path="/auth")
        return response

    signed_in = RedirectResponse(flow.next_path, status_code=303)
    # The callback deletes the flow cookie as soon as it has read it (IAM-002).
    signed_in.delete_cookie(auth_sessions.FLOW_COOKIE, path="/auth")
    signed_in.set_cookie(
        auth_sessions.COOKIE,
        outcome.session_id,
        max_age=int(auth_sessions.ABSOLUTE.total_seconds()),
        path="/",
        **_cookie_args(request),  # type: ignore[arg-type]
    )
    return signed_in


@router.post("/auth/logout")
async def logout(request: Request) -> Response:
    """Sign-out works without a live session (IAM-008).

    A session that went idle still ends at the provider, or the provider's own session would sign the
    member straight back in. The Origin is always checked; when the browser still holds a session row,
    live or not, its CSRF token is checked too.
    """
    c = ctx(request)
    now = c.clock()
    origin = request.headers.get("origin")
    if not origin_ok(origin, c.settings.public_origin):
        raise CsrfRefused()
    id_token: str | None = None
    h = auth_sessions.cookie_hash(request.cookies.get(auth_sessions.COOKIE))
    if h is not None:
        async with c.engine.begin() as conn:
            s = await db_sessions.find(conn, h)
            if s is not None:
                if not csrf_ok(
                    header_token=request.headers.get(auth_sessions.CSRF_HEADER),
                    session_token=s.csrf_token,
                    origin=origin,
                    public_origin=c.settings.public_origin,
                ):
                    raise CsrfRefused()
                id_token = s.id_token
                if await db_sessions.revoke(conn, h, now=now):
                    member = await members.by_id(conn, s.member_id)
                    await audit.insert(
                        conn,
                        action=audit_codes.SIGNED_OUT,
                        actor_member_id=s.member_id,
                        actor_name=member.display_name if member else s.user_name,
                        actor_role=member.role if member else None,
                        subject_member_id=s.member_id,
                        source_ip=client_ip(request),
                        at=now,
                    )
    target = c.oidc.end_session_url(
        id_token=id_token, post_logout_redirect_uri=f"{c.settings.public_origin}/"
    )
    response = JSONResponse({"redirect": target or "/"})
    response.delete_cookie(auth_sessions.COOKIE, path="/")
    return response


@router.post("/auth/keepalive")
async def keepalive(principal: Annotated[Principal, Depends(require(Right.SIGNED_IN))]) -> Response:
    """The gate already moved the idle time; the page script calls this on real use only (IAM-023)."""
    return Response(status_code=204)
