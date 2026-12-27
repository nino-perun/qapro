"""The application factory and the start-up (ARC-020, ARC-021)."""

from __future__ import annotations

import logging
import os
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Final

from fastapi import FastAPI, Request, Response
from fastapi.staticfiles import StaticFiles
from sqlalchemy.ext.asyncio import AsyncEngine

from qapro.auth.clock import Clock, utc_now
from qapro.auth.oidc import OidcClient, new_http_client
from qapro.config.settings import Settings, load_settings
from qapro.db.engine import build_engine, check_schema, ping
from qapro.db.migrate import head_revision
from qapro.web import errors, logs
from qapro.web.context import AppContext
from qapro.web.render import Renderer
from qapro.web.routes import auth, health, members, pages

log = logging.getLogger(__name__)

STATIC: Final = Path(__file__).parent / "static"

# ARC-070, ARC-071. The proxy of the box sets the same; the application sets them too, so the
# development server and the browser checks run under the policy.
SECURITY_HEADERS: Final = {
    "Content-Security-Policy": (
        "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
        "font-src 'self'; connect-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "same-origin",
    "X-Frame-Options": "DENY",
}


def create_app(
    settings: Settings,
    engine: AsyncEngine,
    oidc: OidcClient,
    *,
    clock: Clock = utc_now,
    lifespan: Callable[[FastAPI], AsyncIterator[None]] | None = None,
) -> FastAPI:
    app = FastAPI(
        title="QAPro",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
        lifespan=asynccontextmanager(lifespan) if lifespan else None,
    )
    app.state.ctx = AppContext(settings=settings, engine=engine, oidc=oidc, clock=clock, renderer=Renderer())

    @app.middleware("http")
    async def security_headers(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        response = await call_next(request)
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        if not request.url.path.startswith("/static/"):
            response.headers.setdefault("Cache-Control", "no-store")
        return response

    errors.install(app)
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(pages.router)
    app.include_router(members.router)
    app.mount("/static", StaticFiles(directory=STATIC), name="static")
    return app


def create_app_from_env() -> FastAPI:
    """The entry point for uvicorn: ``uvicorn --factory qapro.web.app:create_app_from_env``.

    Start-up order (ARC-020): settings, the one engine, the database and its revision, the OIDC
    client, then serving. Any failure stops the start with one sentence (ARC-021).
    """
    logs.configure()
    settings = load_settings(os.environ)  # 1. raises SettingsError naming every problem
    engine = build_engine(settings.database_url.reveal())  # 2. the one engine of the process
    http = new_http_client()
    oidc = OidcClient(
        issuer=settings.oidc_issuer,
        client_id=settings.oidc_client_id,
        client_secret=settings.oidc_client_secret.reveal(),
        redirect_uri=f"{settings.public_origin}/auth/callback",
        http=http,
    )

    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        await ping(engine)  # 3. the database answers ...
        await check_schema(engine, head_revision())  # ... at the head of the migrations
        await oidc.discover()  # 4. the OIDC client
        log.info("QAPro started")
        # 5. Background tasks: none in slice 1 (the build read comes with slice 4).
        try:
            yield
        finally:
            await http.aclose()
            await engine.dispose()

    return create_app(settings, engine, oidc, lifespan=lifespan)
