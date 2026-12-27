"""Refusals and how each reaches the member (ARC-044, UX-062): a page for a navigation, JSON with a
sentence in ``detail`` for a fetch."""

from __future__ import annotations

from urllib.parse import quote

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from qapro.auth.gate import Principal
from qapro.web.context import ctx, wants_html


class NotSignedIn(Exception):
    pass


class NotAllowed(Exception):
    def __init__(self, principal: Principal, sentence: str) -> None:
        self.principal = principal
        self.sentence = sentence


class CsrfRefused(Exception):
    pass


class Refused(Exception):
    """A refusal of a change, with the sentence that says what to change (UX-013)."""

    def __init__(self, sentence: str, status: int = 409) -> None:
        self.sentence = sentence
        self.status = status


def install(app: FastAPI) -> None:
    @app.exception_handler(NotSignedIn)
    async def not_signed_in(request: Request, exc: NotSignedIn) -> Response:
        if request.method == "GET" and wants_html(request):
            target = request.url.path
            if request.url.query:
                target += "?" + request.url.query
            response: Response = RedirectResponse(
                f"/auth/login?next={quote(target, safe='')}", status_code=303
            )
        else:
            response = JSONResponse({"detail": "Sign in again."}, status_code=401)
        # The cookie stays: the server refuses a dead session anyway, and sign-out still needs it to
        # find the session's ID token, so the provider's session ends too (IAM-008).
        return response

    @app.exception_handler(NotAllowed)
    async def not_allowed(request: Request, exc: NotAllowed) -> Response:
        if wants_html(request):
            return ctx(request).renderer.page(
                request, "not_allowed.html", exc.principal, status_code=403, sentence=exc.sentence
            )
        return JSONResponse({"detail": exc.sentence}, status_code=403)

    @app.exception_handler(CsrfRefused)
    async def csrf_refused(request: Request, exc: CsrfRefused) -> Response:
        return JSONResponse({"detail": "This page is out of date. Reload it and try again."}, status_code=403)

    @app.exception_handler(Refused)
    async def refused(request: Request, exc: Refused) -> Response:
        return JSONResponse({"detail": exc.sentence}, status_code=exc.status)

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException) -> Response:
        sentence = "This page does not exist." if exc.status_code == 404 else "The request was refused."
        if wants_html(request):
            return ctx(request).renderer.bare(
                request, "error.html", status_code=exc.status_code, sentence=sentence
            )
        return JSONResponse({"detail": sentence}, status_code=exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, exc: RequestValidationError) -> Response:
        return JSONResponse(
            {"detail": "The request is not complete. Reload the page and try again."}, status_code=422
        )
