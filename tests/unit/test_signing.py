"""IAM-002: the signed sign-in cookie."""

from __future__ import annotations

import pytest

from qapro.auth.signing import SignInFlow, read_flow, safe_next_path, sign_flow

SECRET = "k" * 40
FLOW = SignInFlow(state="st", nonce="no", verifier="ve", next_path="/members", issued_at=1000)


def test_round_trip() -> None:
    assert read_flow(sign_flow(FLOW, SECRET), SECRET, now=1000) == FLOW


def test_older_than_ten_minutes_is_refused() -> None:
    value = sign_flow(FLOW, SECRET)
    assert read_flow(value, SECRET, now=1600) is not None
    assert read_flow(value, SECRET, now=1601) is None
    assert read_flow(value, SECRET, now=999) is None


def test_tampered_or_foreign_cookie_is_refused() -> None:
    value = sign_flow(FLOW, SECRET)
    payload, mac = value.split(".")
    assert read_flow(value, "o" * 40, now=1000) is None
    assert read_flow(payload + "." + mac[:-2] + "AA", SECRET, now=1000) is None
    assert read_flow(payload[:-1] + "." + mac, SECRET, now=1000) is None
    assert read_flow("garbage", SECRET, now=1000) is None


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        (None, "/"),
        ("/members", "/members"),
        ("/audit?area=sign_in", "/audit?area=sign_in"),
        ("https://evil.example", "/"),
        ("//evil.example", "/"),
        ("/\\evil.example", "/"),
        ("members", "/"),
        ("/a\nb", "/"),
    ],
)
def test_next_path_stays_on_the_portal(given: str | None, expected: str) -> None:
    assert safe_next_path(given) == expected
