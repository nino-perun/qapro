"""The short signed cookie that carries state, nonce and the PKCE verifier between
``/auth/login`` and ``/auth/callback`` (IAM-002). Signed with HMAC-SHA256; it costs no database write.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
from dataclasses import dataclass
from typing import Final

FLOW_MAX_AGE_SECONDS: Final = 600
_CONTEXT: Final = b"qapro-sign-in-flow-v1"


@dataclass(frozen=True, slots=True)
class SignInFlow:
    state: str
    nonce: str
    verifier: str
    next_path: str
    issued_at: int


def _key(secret: str) -> bytes:
    return hmac.new(secret.encode("utf-8"), _CONTEXT, hashlib.sha256).digest()


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def sign_flow(flow: SignInFlow, secret: str) -> str:
    payload = _b64(
        json.dumps(
            {"s": flow.state, "n": flow.nonce, "v": flow.verifier, "p": flow.next_path, "t": flow.issued_at},
            separators=(",", ":"),
        ).encode("utf-8")
    )
    mac = _b64(hmac.new(_key(secret), payload.encode("ascii"), hashlib.sha256).digest())
    return f"{payload}.{mac}"


def read_flow(value: str, secret: str, *, now: int) -> SignInFlow | None:
    """The flow if the cookie is intact and at most 10 minutes old, else None."""
    try:
        payload, mac = value.split(".", 1)
        expected = _b64(hmac.new(_key(secret), payload.encode("ascii"), hashlib.sha256).digest())
        if not hmac.compare_digest(mac, expected):
            return None
        data = json.loads(_unb64(payload))
        flow = SignInFlow(
            state=str(data["s"]),
            nonce=str(data["n"]),
            verifier=str(data["v"]),
            next_path=str(data["p"]),
            issued_at=int(data["t"]),
        )
    except ValueError, KeyError, TypeError:
        return None
    if not 0 <= now - flow.issued_at <= FLOW_MAX_AGE_SECONDS:
        return None
    return flow


def safe_next_path(path: str | None) -> str:
    """A path on this portal to return to after sign-in, never another site."""
    if not path or not path.startswith("/") or path.startswith("//") or "\\" in path:
        return "/"
    if any(ord(c) < 0x20 for c in path):
        return "/"
    return path
