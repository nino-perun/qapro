"""The settings of the portal, read once from the environment (ARC-030 to ARC-036).

Every setting is an environment variable with the prefix ``QAPRO_``. The reader collects every
problem before it stops, names variables and never their values, and keeps each secret in a
wrapper whose text form is redacted.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final
from urllib.parse import urlsplit

PREFIX: Final = "QAPRO_"


class Secret:
    """A secret value. Its text form never shows the value (ARC-035)."""

    __slots__ = ("_value",)

    def __init__(self, value: str) -> None:
        self._value = value

    def reveal(self) -> str:
        return self._value

    def __repr__(self) -> str:
        return "Secret('**********')"

    def __str__(self) -> str:
        return "**********"

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Secret) and other._value == self._value

    def __hash__(self) -> int:
        return hash(self._value)


class SettingsError(Exception):
    """Every problem of the settings at once (ARC-033). Holds names, never values (ARC-034)."""

    def __init__(self, problems: list[str]) -> None:
        self.problems = problems
        super().__init__("The settings are not valid:\n" + "\n".join(f"- {p}" for p in problems))


SECOND_FACTORS: Final = ("otp", "none")


@dataclass(frozen=True, slots=True)
class Settings:
    public_origin: str
    database_url: Secret
    oidc_issuer: str
    oidc_client_secret: Secret
    session_secret: Secret
    oidc_client_id: str = "qapro"
    oidc_second_factor: str = "otp"
    migrate_database_url: Secret | None = None
    test_database_url: Secret | None = None
    books_location: str | None = None
    s3_bucket: str | None = None
    s3_region: str | None = None
    s3_endpoint: str | None = None
    s3_access_key: Secret | None = None
    s3_secret_key: Secret | None = None
    youtrack_url: str | None = None
    youtrack_token: Secret | None = None
    youtrack_project: str | None = None
    youtrack_assignee: str | None = None
    # Development only: lets the session cookie travel over plain HTTP on localhost.
    insecure_cookies: bool = False

    @property
    def secure_cookies(self) -> bool:
        return not self.insecure_cookies


# name -> (required, secret)
_KNOWN: Final[dict[str, tuple[bool, bool]]] = {
    "PUBLIC_ORIGIN": (True, False),
    "DATABASE_URL": (True, True),
    "MIGRATE_DATABASE_URL": (False, True),
    "TEST_DATABASE_URL": (False, True),
    "OIDC_ISSUER": (True, False),
    "OIDC_CLIENT_ID": (False, False),
    "OIDC_CLIENT_SECRET": (True, True),
    "OIDC_SECOND_FACTOR": (False, False),
    "SESSION_SECRET": (True, True),
    "BOOKS_LOCATION": (False, False),
    "S3_BUCKET": (False, False),
    "S3_REGION": (False, False),
    "S3_ENDPOINT": (False, False),
    "S3_ACCESS_KEY": (False, True),
    "S3_SECRET_KEY": (False, True),
    "YOUTRACK_URL": (False, False),
    "YOUTRACK_TOKEN": (False, True),
    "YOUTRACK_PROJECT": (False, False),
    "YOUTRACK_ASSIGNEE": (False, False),
    "INSECURE_COOKIES": (False, False),
}

# Settings that go together (ARC-036): if any of a group is set, all must be.
_TOGETHER: Final = (
    ("YOUTRACK_URL", "YOUTRACK_TOKEN", "YOUTRACK_PROJECT"),
    ("S3_ACCESS_KEY", "S3_SECRET_KEY"),
)

MIN_SESSION_SECRET: Final = 32


def _origin_problem(name: str, value: str, *, allow_http: bool) -> str | None:
    parts = urlsplit(value)
    schemes = ("https", "http") if allow_http else ("https",)
    if parts.scheme not in schemes or not parts.hostname:
        return f"{PREFIX}{name} must be an https address."
    if parts.path not in ("", "/") or parts.query or parts.fragment:
        return f"{PREFIX}{name} must be an origin only, without a path."
    return None


def load_settings(environ: Mapping[str, str]) -> Settings:
    """Read the settings from a mapping such as ``os.environ``. Raises SettingsError."""
    problems: list[str] = []
    values: dict[str, str] = {}

    for key in sorted(environ):
        if not key.startswith(PREFIX):
            continue
        name = key.removeprefix(PREFIX)
        if name not in _KNOWN:
            problems.append(f"{key} is not a setting of the portal. Remove it or correct its name.")
            continue
        value = environ[key]
        if value.strip() == "":
            # Present but empty is not the same as absent (ARC-032).
            problems.append(f"{key} is present but empty.")
            continue
        values[name] = value.strip()

    for name, (required, _secret) in _KNOWN.items():
        if required and name not in values and f"{PREFIX}{name}" not in environ:
            problems.append(f"{PREFIX}{name} is missing.")

    for group in _TOGETHER:
        present = [n for n in group if n in values]
        if present and len(present) != len(group):
            missing = ", ".join(PREFIX + n for n in group if n not in values)
            problems.append(f"{missing} must be set together with {', '.join(PREFIX + n for n in present)}.")

    insecure = values.get("INSECURE_COOKIES", "false").lower()
    if insecure not in ("true", "false"):
        problems.append(f"{PREFIX}INSECURE_COOKIES must be true or false.")
    insecure_cookies = insecure == "true"

    if "PUBLIC_ORIGIN" in values:
        p = _origin_problem("PUBLIC_ORIGIN", values["PUBLIC_ORIGIN"], allow_http=insecure_cookies)
        if p:
            problems.append(p)
    if "OIDC_ISSUER" in values:
        parts = urlsplit(values["OIDC_ISSUER"])
        if parts.scheme != "https" or not parts.hostname:
            problems.append(f"{PREFIX}OIDC_ISSUER must be an https address.")
    if "SESSION_SECRET" in values and len(values["SESSION_SECRET"]) < MIN_SESSION_SECRET:
        problems.append(f"{PREFIX}SESSION_SECRET must hold at least {MIN_SESSION_SECRET} characters.")
    if values.get("OIDC_SECOND_FACTOR", "otp") not in SECOND_FACTORS:
        problems.append(f"{PREFIX}OIDC_SECOND_FACTOR must be otp or none.")
    for name in ("DATABASE_URL", "MIGRATE_DATABASE_URL", "TEST_DATABASE_URL"):
        if name in values and not values[name].startswith(("postgresql://", "postgresql+psycopg://")):
            problems.append(f"{PREFIX}{name} must be a postgresql:// address.")

    if problems:
        raise SettingsError(problems)

    def secret(name: str) -> Secret | None:
        return Secret(values[name]) if name in values else None

    def text(name: str) -> str | None:
        return values.get(name)

    database_url = secret("DATABASE_URL")
    client_secret = secret("OIDC_CLIENT_SECRET")
    session_secret = secret("SESSION_SECRET")
    if database_url is None or client_secret is None or session_secret is None:  # pragma: no cover
        raise SettingsError(["A required secret is missing."])

    return Settings(
        public_origin=values["PUBLIC_ORIGIN"].rstrip("/"),
        database_url=database_url,
        oidc_issuer=values["OIDC_ISSUER"].rstrip("/"),
        oidc_client_secret=client_secret,
        session_secret=session_secret,
        oidc_client_id=values.get("OIDC_CLIENT_ID", "qapro"),
        oidc_second_factor=values.get("OIDC_SECOND_FACTOR", "otp"),
        migrate_database_url=secret("MIGRATE_DATABASE_URL"),
        test_database_url=secret("TEST_DATABASE_URL"),
        books_location=text("BOOKS_LOCATION"),
        s3_bucket=text("S3_BUCKET"),
        s3_region=text("S3_REGION"),
        s3_endpoint=text("S3_ENDPOINT"),
        s3_access_key=secret("S3_ACCESS_KEY"),
        s3_secret_key=secret("S3_SECRET_KEY"),
        youtrack_url=text("YOUTRACK_URL"),
        youtrack_token=secret("YOUTRACK_TOKEN"),
        youtrack_project=text("YOUTRACK_PROJECT"),
        youtrack_assignee=text("YOUTRACK_ASSIGNEE"),
        insecure_cookies=insecure_cookies,
    )
