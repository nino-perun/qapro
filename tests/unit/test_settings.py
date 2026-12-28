"""ARC-030 to ARC-036."""

from __future__ import annotations

import pytest

from qapro.config.settings import Secret, SettingsError, load_settings

GOOD = {
    "QAPRO_PUBLIC_ORIGIN": "https://qapro.example.test",
    "QAPRO_DATABASE_URL": "postgresql://app:pw-db-1@db/qapro",
    "QAPRO_OIDC_ISSUER": "https://auth.example.test/realms/qapro",
    "QAPRO_OIDC_CLIENT_SECRET": "pw-client-2",
    "QAPRO_SESSION_SECRET": "s" * 40,
}


def problems(env: dict[str, str]) -> list[str]:
    with pytest.raises(SettingsError) as info:
        load_settings(env)
    return info.value.problems


def test_good_settings_load_with_defaults() -> None:
    s = load_settings({**GOOD, "PATH": "/usr/bin"})
    assert s.public_origin == "https://qapro.example.test"
    assert s.oidc_client_id == "qapro"
    assert s.oidc_second_factor == "otp"
    assert s.secure_cookies
    assert s.database_url.reveal() == "postgresql://app:pw-db-1@db/qapro"


def test_unknown_variable_with_the_prefix_stops_the_start() -> None:
    found = problems({**GOOD, "QAPRO_OIDC_CLIENT_SECERT": "x"})
    assert found == [
        "QAPRO_OIDC_CLIENT_SECERT is not a setting of the portal. Remove it or correct its name."
    ]


def test_internal_group_is_not_a_setting_for_tqpro() -> None:
    assert problems({**GOOD, "QAPRO_INTERNAL_GROUP": "/staff"})[0].startswith("QAPRO_INTERNAL_GROUP is not")


def test_absent_and_empty_are_told_apart() -> None:
    env = dict(GOOD)
    del env["QAPRO_OIDC_CLIENT_SECRET"]
    assert problems(env) == ["QAPRO_OIDC_CLIENT_SECRET is missing."]
    assert problems({**GOOD, "QAPRO_OIDC_CLIENT_SECRET": ""}) == [
        "QAPRO_OIDC_CLIENT_SECRET is present but empty."
    ]


def test_every_problem_is_named_at_once() -> None:
    found = problems({"QAPRO_SESSION_SECRET": "short", "QAPRO_TYPO": "1"})
    assert len(found) == 6
    assert any("QAPRO_PUBLIC_ORIGIN is missing" in p for p in found)
    assert any("QAPRO_TYPO" in p for p in found)


def test_no_message_holds_a_value() -> None:
    env = {
        **GOOD,
        "QAPRO_DATABASE_URL": "mysql://user:pw-leak-3@db/x",
        "QAPRO_SESSION_SECRET": "pw-leak-4",
        "QAPRO_PUBLIC_ORIGIN": "ftp://pw-leak-5",
    }
    with pytest.raises(SettingsError) as info:
        load_settings(env)
    assert "pw-leak" not in str(info.value)


def test_secret_text_is_redacted() -> None:
    s = load_settings(GOOD)
    assert "pw-db-1" not in repr(s)
    assert "pw-client-2" not in str(s)
    assert str(Secret("x")) == "**********"


def test_settings_that_go_together() -> None:
    found = problems({**GOOD, "QAPRO_YOUTRACK_URL": "https://track.example.test"})
    assert found == [
        "QAPRO_YOUTRACK_TOKEN, QAPRO_YOUTRACK_PROJECT must be set together with QAPRO_YOUTRACK_URL."
    ]


@pytest.mark.parametrize(
    ("name", "value", "expected"),
    [
        ("QAPRO_PUBLIC_ORIGIN", "http://qapro.example.test", "must be an https address"),
        ("QAPRO_PUBLIC_ORIGIN", "https://qapro.example.test/app", "must be an origin only"),
        ("QAPRO_OIDC_ISSUER", "http://auth", "must be an https address"),
        ("QAPRO_SESSION_SECRET", "x" * 31, "at least 32 characters"),
        ("QAPRO_OIDC_SECOND_FACTOR", "sms", "must be otp or none"),
        ("QAPRO_DATABASE_URL", "sqlite:///x", "must be a postgresql:// address"),
        ("QAPRO_INSECURE_COOKIES", "yes", "must be true or false"),
    ],
)
def test_values_are_checked(name: str, value: str, expected: str) -> None:
    found = problems({**GOOD, name: value})
    assert len(found) == 1
    assert expected in found[0]


def test_plain_http_origin_only_with_insecure_cookies() -> None:
    s = load_settings(
        {**GOOD, "QAPRO_PUBLIC_ORIGIN": "http://127.0.0.1:8000", "QAPRO_INSECURE_COOKIES": "true"}
    )
    assert not s.secure_cookies
