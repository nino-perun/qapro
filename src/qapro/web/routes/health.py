"""Health without a session (ARC-043)."""

from __future__ import annotations

import asyncio
import logging

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from qapro.db.engine import ping
from qapro.web.context import ctx

log = logging.getLogger(__name__)
router = APIRouter()


@router.get("/healthz")
async def healthz() -> JSONResponse:
    """The process breathes. Touches nothing outside, so a database outage never becomes a crash loop."""
    return JSONResponse({"status": "ok"})


@router.get("/readyz")
async def readyz(request: Request) -> JSONResponse:
    try:
        await asyncio.wait_for(ping(ctx(request).engine), timeout=3)
    except Exception as exc:
        log.warning("readiness: the database did not answer (%s)", type(exc).__name__)
        return JSONResponse({"status": "database unavailable"}, status_code=503)
    return JSONResponse({"status": "ready"})
