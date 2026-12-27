"""What the routes share: settings, the one engine, the OIDC client, the clock and the templates."""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncEngine

from qapro.auth.clock import Clock
from qapro.auth.oidc import OidcClient
from qapro.config.settings import Settings
from qapro.web.render import Renderer


@dataclass(frozen=True, slots=True)
class AppContext:
    settings: Settings
    engine: AsyncEngine
    oidc: OidcClient
    clock: Clock
    renderer: Renderer


def ctx(request: Request) -> AppContext:
    value = request.app.state.ctx
    assert isinstance(value, AppContext)
    return value


def client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


def wants_html(request: Request) -> bool:
    return "text/html" in request.headers.get("accept", "")
