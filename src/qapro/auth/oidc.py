"""The OIDC client: code flow with PKCE S256, token checks, refresh and sign-out (IAM-001 to IAM-008).

This is the only module of the auth layer that calls the network (ARC-011). It never logs a token.
"""

from __future__ import annotations

import base64
import hashlib
import json
import logging
import secrets
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any, Final
from urllib.parse import urlencode

import httpx
import jwt

log = logging.getLogger(__name__)

CLOCK_SKEW_SECONDS: Final = 30
JWKS_CACHE_SECONDS: Final = 3600
# A refetch of the keys for an unknown key id waits at least this long after the last fetch.
JWKS_MIN_REFETCH_SECONDS: Final = 60
HTTP_TIMEOUT: Final = httpx.Timeout(10.0, connect=5.0)
ALLOWED_ALGORITHMS: Final = ("RS256", "RS384", "RS512", "PS256", "PS384", "PS512", "ES256", "ES384")
# The value that the provider's one-time code step writes into amr (IAM-015).
OTP_AMR: Final = "otp"


def new_http_client() -> httpx.AsyncClient:
    """The HTTP client of the OIDC client. No redirects are followed."""
    return httpx.AsyncClient(follow_redirects=False, headers={"User-Agent": "QAPro"}, timeout=HTTP_TIMEOUT)


class SignInFailed(Exception):
    """A check of the sign-in failed. The reason goes to the log, never to the page (IAM-007)."""

    def __init__(self, reason: str) -> None:
        self.reason = reason
        super().__init__(reason)


class ProviderUnavailable(Exception):
    """The identity provider did not answer as expected."""


@dataclass(frozen=True, slots=True)
class ProviderMetadata:
    issuer: str
    authorization_endpoint: str
    token_endpoint: str
    jwks_uri: str
    end_session_endpoint: str | None


@dataclass(frozen=True, slots=True)
class PkcePair:
    verifier: str
    challenge: str


def new_pkce() -> PkcePair:
    verifier = secrets.token_urlsafe(64)[:96]
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return PkcePair(verifier=verifier, challenge=challenge)


@dataclass(frozen=True, slots=True)
class Identity:
    """Who signed in, from the ID token (IAM-004)."""

    subject: str
    user_name: str
    full_name: str | None
    email: str | None
    amr: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Grants:
    """What the access token says the member holds (IAM-004, IAM-011, IAM-012)."""

    subject: str
    realm_roles: tuple[str, ...]
    groups: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class SignInResult:
    identity: Identity
    grants: Grants
    id_token: str
    refresh_token: str | None


@dataclass(frozen=True, slots=True)
class RefreshResult:
    grants: Grants
    refresh_token: str | None
    id_token: str | None


class OidcClient:
    def __init__(
        self,
        *,
        issuer: str,
        client_id: str,
        client_secret: str,
        redirect_uri: str,
        http: httpx.AsyncClient,
        clock: Callable[[], float] = time.time,
    ) -> None:
        self._issuer = issuer.rstrip("/")
        self._client_id = client_id
        self._client_secret = client_secret
        self._redirect_uri = redirect_uri
        self._http = http
        self._clock = clock
        self._meta: ProviderMetadata | None = None
        self._keys: dict[str, jwt.PyJWK] = {}
        self._keys_fetched_at = 0.0

    @property
    def client_id(self) -> str:
        return self._client_id

    # -- discovery and keys -------------------------------------------------------------------

    async def discover(self) -> ProviderMetadata:
        """Read the provider's metadata. Called at start-up, so a wrong issuer stops the start."""
        url = f"{self._issuer}/.well-known/openid-configuration"
        doc = await self._get_json(url, what="the discovery document")
        if doc.get("issuer") != self._issuer:
            raise ProviderUnavailable("The discovery document names another issuer.")
        try:
            self._meta = ProviderMetadata(
                issuer=doc["issuer"],
                authorization_endpoint=doc["authorization_endpoint"],
                token_endpoint=doc["token_endpoint"],
                jwks_uri=doc["jwks_uri"],
                end_session_endpoint=doc.get("end_session_endpoint"),
            )
        except KeyError as exc:
            raise ProviderUnavailable(f"The discovery document lacks {exc.args[0]}.") from None
        await self._refresh_keys()
        return self._meta

    @property
    def metadata(self) -> ProviderMetadata:
        if self._meta is None:
            raise ProviderUnavailable("The provider was not discovered.")
        return self._meta

    async def _refresh_keys(self) -> None:
        doc = await self._get_json(self.metadata.jwks_uri, what="the signing keys")
        keys: dict[str, jwt.PyJWK] = {}
        for raw in doc.get("keys", []):
            if raw.get("use", "sig") != "sig" or "kid" not in raw:
                continue
            try:
                keys[raw["kid"]] = jwt.PyJWK(raw)
            except jwt.PyJWKError:
                continue  # a key of a kind this client does not use
        if not keys:
            raise ProviderUnavailable("The provider published no signing key.")
        self._keys = keys
        self._keys_fetched_at = self._clock()

    async def _key_for(self, token: str) -> tuple[jwt.PyJWK, str]:
        try:
            header = jwt.get_unverified_header(token)
        except jwt.PyJWTError:
            raise SignInFailed("The token is not a JWT.") from None
        alg = header.get("alg")
        kid = header.get("kid")
        if alg not in ALLOWED_ALGORITHMS:
            raise SignInFailed(f"The token uses the algorithm {alg!r}, which is not allowed.")
        age = self._clock() - self._keys_fetched_at
        if age > JWKS_CACHE_SECONDS or (kid not in self._keys and age > JWKS_MIN_REFETCH_SECONDS):
            await self._refresh_keys()
        key = self._keys.get(kid) if isinstance(kid, str) else None
        if key is None:
            raise SignInFailed("The token is signed with an unknown key.")
        return key, alg

    # -- the sign-in ----------------------------------------------------------------------------

    def authorization_url(self, *, state: str, nonce: str, challenge: str, fresh: bool = False) -> str:
        """The provider's sign-in page. ``fresh`` asks for a new sign-in, not one from its cookie."""
        params = {
            "response_type": "code",
            "client_id": self._client_id,
            "redirect_uri": self._redirect_uri,
            "scope": "openid profile email",
            "state": state,
            "nonce": nonce,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        }
        if fresh:
            params["prompt"] = "login"
        return f"{self.metadata.authorization_endpoint}?{urlencode(params)}"

    async def finish_sign_in(self, *, code: str, verifier: str, nonce: str) -> SignInResult:
        tokens = await self._token_call(
            {
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": self._redirect_uri,
                "code_verifier": verifier,
            }
        )
        id_token = tokens.get("id_token")
        access_token = tokens.get("access_token")
        if not isinstance(id_token, str) or not isinstance(access_token, str):
            raise SignInFailed("The token answer lacks the ID token or the access token.")
        id_claims = await self._check(id_token, audience=self._client_id)
        if id_claims.get("nonce") != nonce:
            raise SignInFailed("The nonce of the ID token does not match the sign-in.")
        identity = self._identity(id_claims)
        grants = await self._grants(access_token, subject=identity.subject)
        refresh = tokens.get("refresh_token")
        return SignInResult(
            identity=identity,
            grants=grants,
            id_token=id_token,
            refresh_token=refresh if isinstance(refresh, str) else None,
        )

    async def refresh(self, *, refresh_token: str, subject: str) -> RefreshResult:
        """Check the roles again with the refresh token (IAM-021). Raises SignInFailed when refused."""
        tokens = await self._token_call({"grant_type": "refresh_token", "refresh_token": refresh_token})
        access_token = tokens.get("access_token")
        if not isinstance(access_token, str):
            raise SignInFailed("The refresh answer lacks the access token.")
        grants = await self._grants(access_token, subject=subject)
        new_refresh = tokens.get("refresh_token")
        new_id = tokens.get("id_token")
        if isinstance(new_id, str):
            id_claims = await self._check(new_id, audience=self._client_id)
            if id_claims.get("sub") != subject:
                raise SignInFailed("The refreshed ID token names another subject.")
        return RefreshResult(
            grants=grants,
            refresh_token=new_refresh if isinstance(new_refresh, str) else None,
            id_token=new_id if isinstance(new_id, str) else None,
        )

    def end_session_url(self, *, id_token: str | None, post_logout_redirect_uri: str) -> str | None:
        endpoint = self.metadata.end_session_endpoint
        if endpoint is None:
            return None
        params = {"client_id": self._client_id, "post_logout_redirect_uri": post_logout_redirect_uri}
        if id_token:
            params["id_token_hint"] = id_token
        return f"{endpoint}?{urlencode(params)}"

    # -- checks ---------------------------------------------------------------------------------

    async def _check(self, token: str, *, audience: str) -> dict[str, Any]:
        """Signature, issuer, audience, authorised party, expiry and issue time (IAM-003)."""
        key, alg = await self._key_for(token)
        try:
            claims: dict[str, Any] = jwt.decode(
                token,
                key=key,
                algorithms=[alg],
                audience=audience,
                issuer=self._issuer,
                leeway=CLOCK_SKEW_SECONDS,
                options={"require": ["exp", "iat", "iss", "aud", "sub"], "verify_iat": True},
            )
        except jwt.ExpiredSignatureError:
            raise SignInFailed("The token has expired.") from None
        except jwt.ImmatureSignatureError:
            raise SignInFailed("The token is dated in the future.") from None
        except jwt.InvalidAudienceError:
            raise SignInFailed("The token was issued for another client.") from None
        except jwt.InvalidIssuerError:
            raise SignInFailed("The token comes from another issuer.") from None
        except jwt.PyJWTError as exc:
            raise SignInFailed(f"The token is not valid: {type(exc).__name__}.") from None
        iat = claims.get("iat")
        if not isinstance(iat, int | float) or iat > self._clock() + CLOCK_SKEW_SECONDS:
            raise SignInFailed("The token is dated in the future.")
        azp = claims.get("azp")
        if azp is not None and azp != self._client_id:
            raise SignInFailed("The token was issued to another authorised party.")
        return claims

    async def _grants(self, access_token: str, *, subject: str) -> Grants:
        claims = await self._check(access_token, audience=self._client_id)
        if claims.get("sub") != subject:
            raise SignInFailed("The access token names another subject.")
        realm = claims.get("realm_access")
        roles = realm.get("roles", []) if isinstance(realm, Mapping) else []
        groups = claims.get("groups")
        if groups is not None and not isinstance(groups, list):
            log.warning("The groups claim of the access token is not a list; it is ignored.")
            groups = []
        if groups is None:
            # IAM-012: without the mapper the claim is absent. Roles still work; log it.
            log.warning("The access token holds no groups claim: is the group membership mapper missing?")
            groups = []
        return Grants(
            subject=subject,
            realm_roles=tuple(r for r in roles if isinstance(r, str)),
            groups=tuple(g for g in groups if isinstance(g, str)),
        )

    @staticmethod
    def _identity(claims: Mapping[str, Any]) -> Identity:
        subject = claims.get("sub")
        user_name = claims.get("preferred_username") or subject
        if not isinstance(subject, str) or not isinstance(user_name, str):
            raise SignInFailed("The ID token lacks the subject.")
        full_name = claims.get("name")
        email = claims.get("email")
        amr = claims.get("amr") or []
        if isinstance(amr, str):
            amr = [amr]
        return Identity(
            subject=subject,
            user_name=user_name,
            full_name=full_name if isinstance(full_name, str) and full_name.strip() else None,
            email=email if isinstance(email, str) else None,
            amr=tuple(a for a in amr if isinstance(a, str)),
        )

    # -- HTTP -----------------------------------------------------------------------------------

    async def _get_json(self, url: str, *, what: str) -> dict[str, Any]:
        try:
            resp = await self._http.get(url, timeout=HTTP_TIMEOUT)
        except httpx.TimeoutException:
            raise ProviderUnavailable(f"The provider did not send {what} in time.") from None
        except httpx.HTTPError as exc:
            raise ProviderUnavailable(
                f"The provider could not be reached for {what}: {type(exc).__name__}."
            ) from None
        if resp.status_code != 200:
            raise ProviderUnavailable(f"The provider answered {resp.status_code} for {what}.")
        try:
            doc = resp.json()
        except json.JSONDecodeError:
            raise ProviderUnavailable(f"The provider sent {what} that is not JSON.") from None
        if not isinstance(doc, dict):
            raise ProviderUnavailable(f"The provider sent {what} that is not an object.")
        return doc

    async def _token_call(self, form: Mapping[str, str]) -> dict[str, Any]:
        try:
            resp = await self._http.post(
                self.metadata.token_endpoint,
                data=dict(form),
                auth=(self._client_id, self._client_secret),
                timeout=HTTP_TIMEOUT,
            )
        except httpx.TimeoutException:
            raise ProviderUnavailable("The token endpoint did not answer in time.") from None
        except httpx.HTTPError as exc:
            raise ProviderUnavailable(
                f"The token endpoint could not be reached: {type(exc).__name__}."
            ) from None
        if resp.status_code != 200:
            error = ""
            try:
                body = resp.json()
                if isinstance(body, dict) and isinstance(body.get("error"), str):
                    error = body["error"]
            except json.JSONDecodeError:
                pass
            raise SignInFailed(f"The token endpoint refused the call: {resp.status_code} {error}".strip())
        try:
            doc = resp.json()
        except json.JSONDecodeError:
            raise SignInFailed("The token endpoint sent an answer that is not JSON.") from None
        if not isinstance(doc, dict):
            raise SignInFailed("The token endpoint sent an answer that is not an object.")
        return doc
