"""The two checks of every request that changes something (IAM-030)."""

from __future__ import annotations

import hmac


def origin_ok(origin: str | None, public_origin: str) -> bool:
    """The Origin header names the portal itself. Needs no session, so it can run first."""
    if not origin:
        return False
    return origin.rstrip("/") == public_origin.rstrip("/")


def csrf_ok(*, header_token: str | None, session_token: str, origin: str | None, public_origin: str) -> bool:
    if not header_token or not origin_ok(origin, public_origin):
        return False
    return hmac.compare_digest(header_token.encode("utf-8"), session_token.encode("utf-8"))
