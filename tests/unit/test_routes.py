"""IAM-042 and QA-010 point 4: every route declares a right, except health and sign-in.
IAM-045 and decision 27: the top bar of each role."""

from __future__ import annotations

from fastapi.routing import APIRoute
from sqlalchemy.ext.asyncio import create_async_engine

from qapro.auth.oidc import OidcClient
from qapro.auth.rights import Right, Role
from qapro.config.settings import load_settings
from qapro.web.app import create_app
from qapro.web.deps import RIGHT_ATTRIBUTE
from qapro.web.nav import home_for, items_for
from tests.fakes.provider import CLIENT_ID, CLIENT_SECRET, ISSUER, FakeProvider

WITHOUT_RIGHT = {"/healthz", "/readyz", "/", "/auth/login", "/auth/callback"}

SETTINGS = {
    "QAPRO_PUBLIC_ORIGIN": "https://qapro.example.test",
    "QAPRO_DATABASE_URL": "postgresql://app:x@127.0.0.1:1/none",
    "QAPRO_OIDC_ISSUER": ISSUER,
    "QAPRO_OIDC_CLIENT_SECRET": CLIENT_SECRET,
    "QAPRO_SESSION_SECRET": "s" * 40,
}


def _app() -> object:
    settings = load_settings(SETTINGS)
    oidc = OidcClient(
        issuer=ISSUER,
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        redirect_uri="x",
        http=FakeProvider().client(),
    )
    return create_app(settings, create_async_engine("postgresql+psycopg://x@127.0.0.1:1/none"), oidc)


def _api_routes(app: object) -> list[APIRoute]:
    """Every APIRoute, also those inside included routers."""
    found: list[APIRoute] = []
    pending = list(app.routes)  # type: ignore[attr-defined]
    while pending:
        r = pending.pop(0)
        if isinstance(r, APIRoute):
            found.append(r)
        elif hasattr(r, "original_router"):
            pending.extend(r.original_router.routes)
    return found


def _rights(route: APIRoute) -> list[Right]:
    return [
        getattr(d.call, RIGHT_ATTRIBUTE)
        for d in route.dependant.dependencies
        if hasattr(d.call, RIGHT_ATTRIBUTE)
    ]


def test_every_route_declares_exactly_one_right() -> None:
    routes = _api_routes(_app())
    assert len(routes) >= 10
    for route in routes:
        if route.path in WITHOUT_RIGHT:
            assert _rights(route) == [], route.path
        else:
            assert len(_rights(route)) == 1, route.path


def test_changes_are_posts_and_gets_change_nothing() -> None:
    for route in _api_routes(_app()):
        if route.path.startswith(("/members/", "/auth/logout", "/auth/keepalive")):
            assert route.methods == {"POST"}, route.path


def test_the_top_bar_of_each_role() -> None:
    def keys(role: Role) -> list[str]:
        return [i.key for i in items_for(role)]

    assert keys(Role.TESTER) == ["my_work", "guide"]
    assert keys(Role.VIEWER) == ["guide"]
    assert keys(Role.TEST_LEAD) == ["my_work", "members", "guide"]
    assert keys(Role.ADMINISTRATOR) == ["my_work", "members", "guide"]
    assert home_for(Role.VIEWER) == "/guide"
    assert home_for(Role.TESTER) == "/my-work"
