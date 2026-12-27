"""IAM-001, IAM-003, IAM-004: every check of the tokens, one at a time, against real signatures."""

from __future__ import annotations

import time
from collections.abc import AsyncIterator

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa

from qapro.auth.oidc import OidcClient, ProviderUnavailable, SignInFailed, new_pkce
from tests.fakes.provider import CLIENT_ID, CLIENT_SECRET, ISSUER, FakeProvider, new_user

REDIRECT = "https://qapro.example.test/auth/callback"


@pytest.fixture
def provider() -> FakeProvider:
    return FakeProvider()


@pytest.fixture
async def client(provider: FakeProvider) -> AsyncIterator[OidcClient]:
    http = provider.client()
    c = OidcClient(
        issuer=ISSUER, client_id=CLIENT_ID, client_secret=CLIENT_SECRET, redirect_uri=REDIRECT, http=http
    )
    await c.discover()
    yield c
    await http.aclose()


async def _sign_in(client: OidcClient, provider: FakeProvider, roles: list[str] | None = None) -> object:
    pkce = new_pkce()
    url = client.authorization_url(state="st", nonce="nonce-1", challenge=pkce.challenge)
    code, _ = provider.approve(url, new_user(roles or ["qa-tester"]))
    return await client.finish_sign_in(code=code, verifier=pkce.verifier, nonce="nonce-1")


async def test_a_good_sign_in_gives_identity_roles_and_groups(
    client: OidcClient, provider: FakeProvider
) -> None:
    result = await _sign_in(client, provider, ["qa-lead"])
    assert result.identity.full_name == "Lina Haddad"  # type: ignore[attr-defined]
    assert result.identity.amr == ("pwd", "otp")  # type: ignore[attr-defined]
    assert "qa-lead" in result.grants.realm_roles  # type: ignore[attr-defined]
    assert result.grants.groups == ("/qa-leads",)  # type: ignore[attr-defined]
    assert result.refresh_token  # type: ignore[attr-defined]


def test_authorization_url_uses_pkce_s256(client: OidcClient) -> None:
    url = client.authorization_url(state="s", nonce="n", challenge="c")
    assert url.startswith(f"{ISSUER}/protocol/openid-connect/auth?")
    assert "code_challenge_method=S256" in url
    assert "response_type=code" in url


def test_a_fresh_sign_in_asks_the_provider_not_to_use_its_cookie(client: OidcClient) -> None:
    assert "prompt=" not in client.authorization_url(state="s", nonce="n", challenge="c")
    assert "prompt=login" in client.authorization_url(state="s", nonce="n", challenge="c", fresh=True)


async def test_a_token_answer_that_is_not_json_fails_the_sign_in(
    client: OidcClient, provider: FakeProvider
) -> None:
    provider.token_text = "<html>Bad gateway</html>"
    with pytest.raises(SignInFailed, match="not JSON"):
        await _sign_in(client, provider)


async def test_a_refresh_answer_that_is_not_json_fails_the_re_check(
    client: OidcClient, provider: FakeProvider
) -> None:
    result = await _sign_in(client, provider)
    provider.token_text = "<html>Bad gateway</html>"
    with pytest.raises(SignInFailed, match="not JSON"):
        await client.refresh(
            refresh_token=result.refresh_token,  # type: ignore[attr-defined]
            subject=result.identity.subject,  # type: ignore[attr-defined]
        )


async def test_a_wrong_verifier_is_refused_by_the_provider(
    client: OidcClient, provider: FakeProvider
) -> None:
    pkce = new_pkce()
    url = client.authorization_url(state="st", nonce="n", challenge=pkce.challenge)
    code, _ = provider.approve(url, new_user(["qa-tester"]))
    with pytest.raises(SignInFailed, match="refused the call"):
        await client.finish_sign_in(code=code, verifier=new_pkce().verifier, nonce="n")


async def test_a_code_works_once(client: OidcClient, provider: FakeProvider) -> None:
    pkce = new_pkce()
    url = client.authorization_url(state="st", nonce="n", challenge=pkce.challenge)
    code, _ = provider.approve(url, new_user(["qa-tester"]))
    await client.finish_sign_in(code=code, verifier=pkce.verifier, nonce="n")
    with pytest.raises(SignInFailed):
        await client.finish_sign_in(code=code, verifier=pkce.verifier, nonce="n")


@pytest.mark.parametrize(
    ("override", "message"),
    [
        ({"iss": "https://auth.example.test/realms/other"}, "another issuer"),
        ({"aud": "another-client"}, "another client"),
        ({"azp": "another-client"}, "another authorised party"),
        ({"exp": int(time.time()) - 31, "iat": int(time.time()) - 400}, "expired"),
        ({"iat": int(time.time()) + 120}, "dated in the future"),
        ({"nonce": "replayed"}, "nonce"),
    ],
)
async def test_each_id_token_check_refuses(
    client: OidcClient, provider: FakeProvider, override: dict[str, object], message: str
) -> None:
    provider.id_overrides = override
    with pytest.raises(SignInFailed, match=message):
        await _sign_in(client, provider)


async def test_clock_skew_of_thirty_seconds_is_allowed(client: OidcClient, provider: FakeProvider) -> None:
    provider.id_overrides = {"exp": int(time.time()) - 20, "iat": int(time.time()) - 300}
    await _sign_in(client, provider)


@pytest.mark.parametrize(
    ("override", "message"),
    [
        ({"aud": ["account"]}, "another client"),
        ({"iss": "https://elsewhere.example.test"}, "another issuer"),
        ({"sub": "someone-else"}, "another subject"),
        ({"exp": int(time.time()) - 60, "iat": int(time.time()) - 400}, "expired"),
    ],
)
async def test_each_access_token_check_refuses(
    client: OidcClient, provider: FakeProvider, override: dict[str, object], message: str
) -> None:
    provider.access_overrides = override
    with pytest.raises(SignInFailed, match=message):
        await _sign_in(client, provider)


async def test_a_token_signed_by_another_key_is_refused(client: OidcClient, provider: FakeProvider) -> None:
    provider.sign_with = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    with pytest.raises(SignInFailed, match="not valid"):
        await _sign_in(client, provider)


async def test_an_unknown_key_id_is_refused(client: OidcClient, provider: FakeProvider) -> None:
    provider.kid = "key-2"  # the keys endpoint now publishes key-2, but the cache is fresh
    with pytest.raises(SignInFailed, match="unknown key"):
        await _sign_in(client, provider)


async def test_the_none_algorithm_is_refused(client: OidcClient) -> None:
    token = jwt.encode({"sub": "x"}, key=None, algorithm="none")  # type: ignore[arg-type]
    with pytest.raises(SignInFailed, match="not allowed"):
        await client._check(token, audience=CLIENT_ID)


async def test_a_groups_claim_that_is_not_a_list_is_ignored(
    client: OidcClient, provider: FakeProvider
) -> None:
    provider.access_overrides = {"groups": "/qa-admins"}
    result = await _sign_in(client, provider)
    assert result.grants.groups == ()  # type: ignore[attr-defined]


async def test_missing_groups_claim_still_signs_in(client: OidcClient, provider: FakeProvider) -> None:
    provider.access_overrides = {"groups": None}
    result = await _sign_in(client, provider)
    assert result.grants.groups == ()  # type: ignore[attr-defined]


async def test_refresh_returns_the_newest_refresh_token(client: OidcClient, provider: FakeProvider) -> None:
    first = await _sign_in(client, provider, ["qa-viewer"])
    refreshed = await client.refresh(
        refresh_token=first.refresh_token,  # type: ignore[attr-defined]
        subject=first.identity.subject,  # type: ignore[attr-defined]
    )
    assert refreshed.refresh_token
    assert refreshed.refresh_token != first.refresh_token  # type: ignore[attr-defined]
    assert "qa-viewer" in refreshed.grants.realm_roles
    provider.refuse_refresh = True
    with pytest.raises(SignInFailed):
        await client.refresh(refresh_token=refreshed.refresh_token, subject=first.identity.subject)  # type: ignore[attr-defined]


async def test_discovery_refuses_a_document_of_another_issuer(provider: FakeProvider) -> None:
    provider.discovery_issuer = "https://auth.example.test/realms/qapro-copy"
    http = provider.client()
    c = OidcClient(issuer=ISSUER, client_id=CLIENT_ID, client_secret="x", redirect_uri=REDIRECT, http=http)
    with pytest.raises(ProviderUnavailable, match="another issuer"):
        await c.discover()
    await http.aclose()


async def test_discovery_refuses_another_issuer(provider: FakeProvider) -> None:
    http = provider.client()
    c = OidcClient(
        issuer="https://auth.example.test/realms/qapro/",
        client_id=CLIENT_ID,
        client_secret="x",
        redirect_uri=REDIRECT,
        http=http,
    )
    await c.discover()  # a trailing slash is the same issuer
    other = OidcClient(
        issuer="https://auth.example.test/realms/other",
        client_id=CLIENT_ID,
        client_secret="x",
        redirect_uri=REDIRECT,
        http=http,
    )
    with pytest.raises(ProviderUnavailable):
        await other.discover()
    await http.aclose()


def test_end_session_url_carries_the_hint(client: OidcClient) -> None:
    url = client.end_session_url(id_token="tok", post_logout_redirect_uri="https://qapro.example.test/")
    assert url is not None
    assert "id_token_hint=tok" in url
    assert "post_logout_redirect_uri=https%3A%2F%2Fqapro.example.test%2F" in url
