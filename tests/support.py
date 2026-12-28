"""Helpers shared by the unit and the integration tests."""

from __future__ import annotations

from fastapi.routing import APIRoute


def api_routes(app: object) -> list[APIRoute]:
    """Every APIRoute of the app, also those inside included routers."""
    found: list[APIRoute] = []
    pending = list(app.routes)  # type: ignore[attr-defined]
    while pending:
        r = pending.pop(0)
        if isinstance(r, APIRoute):
            found.append(r)
        elif hasattr(r, "original_router"):
            pending.extend(r.original_router.routes)
    return found
