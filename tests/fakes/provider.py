"""A fake OIDC provider: discovery, keys, token endpoint and real RS256 signatures (QA-032)."""

from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import secrets
import time
import uuid
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import parse_qs

import httpx
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa

ISSUER = "https://auth.example.test/realms/qapro"
CLIENT_ID = "qapro"
CLIENT_SECRET = "client-secret-for-tests"


def _new_key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


def _jwk(key: rsa.RSAPrivateKey, kid: str) -> dict[str, Any]:
    raw = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key()))
    raw.update({"kid": kid, "use": "sig", "alg": "RS256"})
    return dict(raw)


@dataclass
class User:
    subject: str
    user_name: str
    full_name: str | None = None
    email: str | None = None
    realm_roles: list[str] = field(default_factory=list)
    groups: list[str] = field(default_factory=list)
    amr: list[str] = field(default_factory=lambda: ["pwd", "otp"])


@dataclass
class PendingCode:
    user: User
    nonce: str
    challenge: str
    redirect_uri: str


class FakeProvider:
    """Answers the calls of OidcClient through an httpx.MockTransport."""

    def __init__(self) -> None:
        self.key = _new_key()
        self.kid = "key-1"
        self.codes: dict[str, PendingCode] = {}
        self.refresh_tokens: dict[str, User] = {}
        self.calls: list[str] = []
        self.refuse_refresh = False
        # Changes applied to every issued token, for tests of single checks.
        self.id_overrides: dict[str, Any] = {}
        self.access_overrides: dict[str, Any] = {}
        self.sign_with: rsa.RSAPrivateKey | None = None
        # The issuer the discovery document names; another value tests the start-up check.
        self.discovery_issuer = ISSUER
        # A body other than JSON for every token answer of status 200, for the client's own check.
        self.token_text: str | None = None
        # Refresh calls take this long, so two requests can meet at the re-check.
        self.refresh_delay = 0.0
        self.refreshes = 0
        # The prompt parameter of the last approved sign-in: "login" asks for a fresh sign-in.
        self.last_prompt: str | None = None

    # -- the browser part, done by the test ----------------------------------------------------

    def approve(self, authorization_url: str, user: User) -> tuple[str, str]:
        """What the provider does when the user signs in: returns (code, state)."""
        query = parse_qs(authorization_url.split("?", 1)[1])
        assert query["code_challenge_method"] == ["S256"]
        assert query["client_id"] == [CLIENT_ID]
        self.last_prompt = query.get("prompt", [None])[0]
        code = secrets.token_urlsafe(16)
        self.codes[code] = PendingCode(
            user=user,
            nonce=query["nonce"][0],
            challenge=query["code_challenge"][0],
            redirect_uri=query["redirect_uri"][0],
        )
        return code, query["state"][0]

    # -- tokens -----------------------------------------------------------------------------------

    def _sign(self, claims: dict[str, Any]) -> str:
        key = self.sign_with or self.key
        return jwt.encode(claims, key, algorithm="RS256", headers={"kid": self.kid})

    def id_token(self, user: User, nonce: str | None) -> str:
        now = int(time.time())
        claims: dict[str, Any] = {
            "iss": ISSUER,
            "aud": CLIENT_ID,
            "azp": CLIENT_ID,
            "sub": user.subject,
            "iat": now,
            "exp": now + 300,
            "preferred_username": user.user_name,
            "amr": user.amr,
        }
        if nonce is not None:
            claims["nonce"] = nonce
        if user.full_name:
            claims["name"] = user.full_name
        if user.email:
            claims["email"] = user.email
        claims.update(self.id_overrides)
        return self._sign({k: v for k, v in claims.items() if v is not None})

    def access_token(self, user: User) -> str:
        now = int(time.time())
        claims: dict[str, Any] = {
            "iss": ISSUER,
            "aud": [CLIENT_ID, "account"],
            "azp": CLIENT_ID,
            "sub": user.subject,
            "iat": now,
            "exp": now + 300,
            "realm_access": {"roles": [*user.realm_roles, "default-roles-qapro"]},
            "groups": user.groups,
        }
        claims.update(self.access_overrides)
        return self._sign({k: v for k, v in claims.items() if v is not None})

    def _tokens(self, user: User, nonce: str | None) -> dict[str, Any]:
        refresh = secrets.token_urlsafe(24)
        self.refresh_tokens[refresh] = user
        return {
            "access_token": self.access_token(user),
            "id_token": self.id_token(user, nonce),
            "refresh_token": refresh,
            "token_type": "Bearer",
        }

    # -- HTTP -------------------------------------------------------------------------------------

    def handler(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path
        self.calls.append(f"{request.method} {path}")
        base = "/realms/qapro"
        if path == f"{base}/.well-known/openid-configuration":
            return httpx.Response(
                200,
                json={
                    "issuer": self.discovery_issuer,
                    "authorization_endpoint": f"{ISSUER}/protocol/openid-connect/auth",
                    "token_endpoint": f"{ISSUER}/protocol/openid-connect/token",
                    "jwks_uri": f"{ISSUER}/protocol/openid-connect/certs",
                    "end_session_endpoint": f"{ISSUER}/protocol/openid-connect/logout",
                },
            )
        if path == f"{base}/protocol/openid-connect/certs":
            return httpx.Response(200, json={"keys": [_jwk(self.key, self.kid)]})
        if path == f"{base}/protocol/openid-connect/token":
            return self._token(request)
        return httpx.Response(404)

    def _token(self, request: httpx.Request) -> httpx.Response:
        auth = request.headers.get("authorization", "")
        expected = "Basic " + base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
        if auth != expected:
            return httpx.Response(401, json={"error": "unauthorized_client"})
        form = {k: v[0] for k, v in parse_qs(request.content.decode()).items()}
        if form.get("grant_type") == "authorization_code":
            pending = self.codes.pop(form.get("code", ""), None)
            if pending is None:
                return httpx.Response(400, json={"error": "invalid_grant"})
            verifier = form.get("code_verifier", "")
            digest = hashlib.sha256(verifier.encode()).digest()
            challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
            if challenge != pending.challenge or form.get("redirect_uri") != pending.redirect_uri:
                return httpx.Response(400, json={"error": "invalid_grant"})
            if self.token_text is not None:
                return httpx.Response(200, text=self.token_text)
            return httpx.Response(200, json=self._tokens(pending.user, pending.nonce))
        if form.get("grant_type") == "refresh_token":
            user = self.refresh_tokens.get(form.get("refresh_token", ""))
            self.refreshes += 1
            if user is None or self.refuse_refresh:
                return httpx.Response(400, json={"error": "invalid_grant"})
            if self.token_text is not None:
                return httpx.Response(200, text=self.token_text)
            body = self._tokens(user, None)
            return httpx.Response(200, json=body)
        return httpx.Response(400, json={"error": "unsupported_grant_type"})

    async def _handle(self, request: httpx.Request) -> httpx.Response:
        if self.refresh_delay and b"grant_type=refresh_token" in request.content:
            await asyncio.sleep(self.refresh_delay)
        return self.handler(request)

    def client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(transport=httpx.MockTransport(self._handle))


def new_user(roles: list[str], *, name: str = "Lina Haddad", user_name: str = "lina.haddad") -> User:
    return User(
        subject=str(uuid.uuid4()),
        user_name=user_name,
        full_name=name,
        email=f"{user_name}@example.test",
        realm_roles=roles,
        groups=[f"/{r}s" for r in roles],
    )
