"""Sessions held on the server (IAM-020 to IAM-024)."""

from __future__ import annotations

import hashlib
import secrets
from datetime import timedelta
from typing import Final

ABSOLUTE: Final = timedelta(hours=8)
IDLE: Final = timedelta(minutes=20)
RECHECK: Final = timedelta(minutes=10)
# IAM-022: idle plus re-check must not exceed the provider's idle timeout (30 minutes for qapro).
PROVIDER_IDLE: Final = timedelta(minutes=30)
assert IDLE + RECHECK <= PROVIDER_IDLE

COOKIE: Final = "qapro_session"
FLOW_COOKIE: Final = "qapro_sign_in"
CSRF_HEADER: Final = "X-QAPRO-CSRF"


def new_session_id() -> str:
    """256 random bits (IAM-020)."""
    return secrets.token_urlsafe(32)


def session_hash(session_id: str) -> str:
    """The database keeps only this SHA-256, never the identifier."""
    return hashlib.sha256(session_id.encode("ascii", errors="strict")).hexdigest()


def cookie_hash(cookie: str | None) -> str | None:
    """The hash of a session cookie, or None for no cookie or one that cannot be a session id."""
    if not cookie:
        return None
    try:
        return session_hash(cookie)
    except UnicodeEncodeError:
        return None


def new_csrf_token() -> str:
    return secrets.token_urlsafe(32)
