"""Server-side pages with Jinja2: autoescape always, a misspelt variable is an error (ARC table)."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from fastapi import Request
from fastapi.responses import HTMLResponse
from jinja2 import Environment, PackageLoader, StrictUndefined, select_autoescape

from qapro.auth.gate import Principal
from qapro.auth.rights import ROLE_LABELS, Role
from qapro.web.nav import items_for

PORTAL_NAME = "QAPro"


def format_date(value: datetime | None) -> str:
    """3 December 2026 (UX-014)."""
    if value is None:
        return ""
    v = value.astimezone(UTC)
    return f"{v.day} {v:%B %Y}"


def format_time(value: datetime | None) -> str:
    """3 December 2026, 14:05 UTC (UX-014)."""
    if value is None:
        return ""
    v = value.astimezone(UTC)
    return f"{v.day} {v:%B %Y}, {v:%H:%M} UTC"


def format_clock(value: datetime | None) -> str:
    """14:05, in UTC, for a column whose heading says UTC (UX-014)."""
    if value is None:
        return ""
    return f"{value.astimezone(UTC):%H:%M}"


def role_label(value: str | Role) -> str:
    try:
        return ROLE_LABELS[Role(value)]
    except ValueError:
        return str(value)


def build_environment() -> Environment:
    env = Environment(
        loader=PackageLoader("qapro.web", "templates"),
        autoescape=select_autoescape(default=True, default_for_string=True),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["date"] = format_date
    env.filters["time"] = format_time
    env.filters["clock"] = format_clock
    env.filters["role_label"] = role_label
    env.globals["portal_name"] = PORTAL_NAME
    return env


class Renderer:
    def __init__(self, env: Environment | None = None) -> None:
        self.env = env or build_environment()

    def page(
        self,
        request: Request,
        template: str,
        principal: Principal,
        *,
        status_code: int = 200,
        active: str = "",
        **values: Any,
    ) -> HTMLResponse:
        """A page inside the top bar, for a signed-in member."""
        html = self.env.get_template(template).render(
            principal=principal,
            nav=items_for(principal.role),
            active=active,
            csrf_token=principal.csrf_token,
            **values,
        )
        return HTMLResponse(html, status_code=status_code)

    def bare(self, request: Request, template: str, *, status_code: int = 200, **values: Any) -> HTMLResponse:
        """A page without a member: sign-in, refusals of the sign-in, errors."""
        html = self.env.get_template(template).render(
            principal=None, nav=[], active="", csrf_token="", **values
        )
        return HTMLResponse(html, status_code=status_code)
