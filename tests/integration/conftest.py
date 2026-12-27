"""Fixtures of the integration tests (QA-002): a real PostgreSQL 16, rebuilt with the migrations.

The tests refuse to run without QAPRO_TEST_DATABASE_URL, and refuse an address that is not a local
database whose name ends in ``_test``, so they can never touch a real database.
"""

from __future__ import annotations

import os
from collections.abc import AsyncIterator, Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from urllib.parse import urlsplit, urlunsplit

import httpx
import pytest
from fastapi import FastAPI
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.ext.asyncio import AsyncEngine

from qapro.auth.oidc import OidcClient
from qapro.config.settings import load_settings
from qapro.db import migrate
from qapro.db.engine import build_engine
from qapro.db.urls import sqlalchemy_url
from qapro.web.app import create_app
from tests.fakes.provider import CLIENT_ID, CLIENT_SECRET, ISSUER, FakeProvider

ORIGIN = "https://qapro.example.test"


def _owner_url() -> str:
    url = os.environ.get("QAPRO_TEST_DATABASE_URL")
    if not url:
        pytest.exit(
            "QAPRO_TEST_DATABASE_URL is missing. Run tools/test-db.sh, or use make check-db.", returncode=2
        )
    parts = urlsplit(url)
    if parts.hostname not in ("127.0.0.1", "localhost", "::1") or not parts.path.rstrip("/").endswith(
        "_test"
    ):
        pytest.exit(
            "QAPRO_TEST_DATABASE_URL must name a local database whose name ends in _test.", returncode=2
        )
    return url


def _app_url(owner_url: str) -> str:
    """The same database as the application role; tools/test-db.sh gives both roles one password."""
    parts = urlsplit(owner_url)
    netloc = parts.netloc.replace("qapro_owner:", "qapro_app:", 1)
    return urlunsplit(parts._replace(netloc=netloc))


@pytest.fixture(scope="session")
def owner_url() -> str:
    return _owner_url()


@pytest.fixture(scope="session")
def app_url(owner_url: str) -> str:
    return _app_url(owner_url)


@pytest.fixture(scope="session")
def owner_engine(owner_url: str) -> Iterator[Engine]:
    engine = create_engine(sqlalchemy_url(owner_url))
    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA IF EXISTS qapro CASCADE"))
    migrate.upgrade(owner_url)
    yield engine
    engine.dispose()


@pytest.fixture
def clean(owner_engine: Engine) -> None:
    """Empty every table before a test. Only the owner can, which is the point of the grants."""
    with owner_engine.begin() as conn:
        conn.execute(
            text("TRUNCATE qapro.audit_row, qapro.web_session, qapro.member RESTART IDENTITY CASCADE")
        )


@pytest.fixture
async def engine(app_url: str, clean: None) -> AsyncIterator[AsyncEngine]:
    e = build_engine(app_url)
    yield e
    await e.dispose()


@dataclass
class FakeClock:
    now: datetime = field(default_factory=lambda: datetime.now(UTC).replace(microsecond=0))

    def __call__(self) -> datetime:
        return self.now

    def advance(self, **kwargs: float) -> None:
        self.now += timedelta(**kwargs)


@dataclass
class Portal:
    """A running portal on the test database, with a fake provider and a fake clock."""

    http: httpx.AsyncClient
    provider: FakeProvider
    clock: FakeClock
    engine: AsyncEngine
    oidc: OidcClient
    app: FastAPI

    def browser(self) -> httpx.AsyncClient:
        """A second browser on the same portal, with cookies of its own."""
        return httpx.AsyncClient(
            transport=httpx.ASGITransport(app=self.app), base_url=ORIGIN, headers={"Accept": "text/html"}
        )


def make_settings(**extra: str) -> dict[str, str]:
    return {
        "QAPRO_PUBLIC_ORIGIN": ORIGIN,
        "QAPRO_DATABASE_URL": "postgresql://unused@127.0.0.1/unused_test",
        "QAPRO_OIDC_ISSUER": ISSUER,
        "QAPRO_OIDC_CLIENT_SECRET": CLIENT_SECRET,
        "QAPRO_SESSION_SECRET": "session-secret-for-tests-" + "x" * 16,
        **extra,
    }


@pytest.fixture
async def portal(engine: AsyncEngine) -> AsyncIterator[Portal]:
    provider = FakeProvider()
    provider_http = provider.client()
    oidc = OidcClient(
        issuer=ISSUER,
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        redirect_uri=f"{ORIGIN}/auth/callback",
        http=provider_http,
    )
    await oidc.discover()
    clock = FakeClock()
    app = create_app(load_settings(make_settings()), engine, oidc, clock=clock)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url=ORIGIN, headers={"Accept": "text/html"}
    ) as http:
        yield Portal(http=http, provider=provider, clock=clock, engine=engine, oidc=oidc, app=app)
    await provider_http.aclose()
