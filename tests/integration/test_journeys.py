"""The journeys of slice 1 through the running app, on a real database, with a fake provider.

IAM-001 to IAM-008, IAM-020 to IAM-024, IAM-030, IAM-040 to IAM-045, IAM-050 to IAM-056,
IAM-060 to IAM-064, ARC-040, ARC-041, ARC-043, ARC-044, ARC-060.
"""

from __future__ import annotations

import asyncio
from typing import Any

import httpx
import pytest
from sqlalchemy import text
from sqlalchemy.engine import Engine

from qapro.auth.oidc import new_pkce
from qapro.auth.signin import SignedIn, complete_sign_in
from qapro.db import members as db_members
from qapro.db import sessions as db_sessions
from tests.fakes.provider import User, new_user
from tests.integration.conftest import ORIGIN, Portal
from tests.support import api_routes

pytestmark = pytest.mark.integration

JSON = {"Accept": "application/json"}


async def sign_in(
    portal: Portal, user: User, *, next_path: str | None = None, http: httpx.AsyncClient | None = None
) -> httpx.Response:
    """The whole browser journey: login, the provider, the callback. Returns the callback's answer."""
    browser = http or portal.http
    url = "/auth/login" + (f"?next={next_path}" if next_path else "")
    login = await browser.get(url)
    assert login.status_code == 303
    code, state = portal.provider.approve(login.headers["location"], user)
    return await browser.get(f"/auth/callback?code={code}&state={state}")


def csrf(page: httpx.Response) -> dict[str, str]:
    marker = 'name="qapro-csrf" content="'
    start = page.text.index(marker) + len(marker)
    return {"X-QAPRO-CSRF": page.text[start : page.text.index('"', start)], "Origin": ORIGIN, **JSON}


async def rows(portal: Portal, sql: str, **params: Any) -> list[Any]:
    async with portal.engine.connect() as conn:
        return list((await conn.execute(text(sql), params)).all())


async def actions(portal: Portal) -> list[str]:
    return [r[0] for r in await rows(portal, "SELECT action FROM qapro.audit_row ORDER BY id")]


# -- health ------------------------------------------------------------------------------------


async def test_health_needs_no_session(portal: Portal) -> None:
    assert (await portal.http.get("/healthz")).json() == {"status": "ok"}
    assert (await portal.http.get("/readyz")).json() == {"status": "ready"}


# -- sign-in -----------------------------------------------------------------------------------


async def test_a_navigation_without_a_session_goes_to_the_sign_in(portal: Portal) -> None:
    r = await portal.http.get("/members?x=1")
    assert r.status_code == 303
    assert r.headers["location"] == "/auth/login?next=%2Fmembers%3Fx%3D1"
    r = await portal.http.get("/members", headers=JSON)
    assert r.status_code == 401
    assert r.json() == {"detail": "Sign in again."}


async def test_a_first_sign_in_makes_the_member_and_lands_with_the_right_role(portal: Portal) -> None:
    user = new_user(["qa-tester"])
    r = await sign_in(portal, user, next_path="/guide")
    assert r.status_code == 303
    assert r.headers["location"] == "/guide"
    set_cookies = r.headers.get_list("set-cookie")
    session_cookie = next(c for c in set_cookies if c.startswith("qapro_session="))
    assert "HttpOnly" in session_cookie
    assert "Secure" in session_cookie
    assert "samesite=lax" in session_cookie.lower()
    assert any(c.startswith("qapro_sign_in=") and "Max-Age=0" in c for c in set_cookies)  # IAM-002

    page = await portal.http.get("/my-work")
    assert page.status_code == 200
    assert "Nothing waits for you yet" in page.text
    assert "Lina Haddad" in page.text
    assert ">Members and audit<" not in page.text  # IAM-045: a tester's top bar
    assert "script-src 'self'" in page.headers["content-security-policy"]

    m = await rows(portal, "SELECT role, state, user_name, email FROM qapro.member")
    assert m == [("tester", "active", "lina.haddad", "lina.haddad@example.test")]
    assert await actions(portal) == ["member_created", "signed_in"]
    stored = await rows(portal, "SELECT id FROM qapro.web_session")
    assert len(stored[0][0]) == 64  # the SHA-256, never the identifier (IAM-020)
    assert stored[0][0] not in session_cookie


async def test_the_highest_role_wins_and_the_member_lands_on_their_page(portal: Portal) -> None:
    r = await sign_in(portal, new_user(["qa-viewer", "qa-lead"]))
    assert r.headers["location"] == "/"
    home = await portal.http.get("/")
    assert home.headers["location"] == "/my-work"
    assert await rows(portal, "SELECT role FROM qapro.member") == [("test_lead",)]


async def test_a_viewer_lands_on_the_guide(portal: Portal) -> None:
    await sign_in(portal, new_user(["qa-viewer"]))
    assert (await portal.http.get("/")).headers["location"] == "/guide"


async def test_a_code_cannot_be_used_twice(portal: Portal) -> None:
    login = await portal.http.get("/auth/login")
    code, state = portal.provider.approve(login.headers["location"], new_user(["qa-tester"]))
    first = await portal.http.get(f"/auth/callback?code={code}&state={state}")
    assert first.status_code == 303
    again = await portal.http.get(f"/auth/callback?code={code}&state={state}")
    assert again.status_code == 400
    assert "The sign-in did not work. Try again." in again.text


async def test_a_callback_without_its_cookie_or_with_another_state_fails(portal: Portal) -> None:
    login = await portal.http.get("/auth/login")
    code, _ = portal.provider.approve(login.headers["location"], new_user(["qa-tester"]))
    r = await portal.http.get(f"/auth/callback?code={code}&state=forged")
    assert r.status_code == 400
    assert "The sign-in did not work. Try again." in r.text
    portal.http.cookies.clear()
    r = await portal.http.get(f"/auth/callback?code={code}&state=whatever")
    assert r.status_code == 400
    assert await rows(portal, "SELECT * FROM qapro.member") == []


async def test_an_old_sign_in_cookie_is_refused(portal: Portal) -> None:
    login = await portal.http.get("/auth/login")
    code, state = portal.provider.approve(login.headers["location"], new_user(["qa-tester"]))
    portal.clock.advance(minutes=11)
    r = await portal.http.get(f"/auth/callback?code={code}&state={state}")
    assert r.status_code == 400


async def test_a_member_without_a_role_is_told_so_and_audited(portal: Portal) -> None:
    r = await sign_in(portal, new_user([]))
    assert r.status_code == 403
    assert "Your account has no role in the portal. Ask your test lead." in r.text
    assert await rows(portal, "SELECT * FROM qapro.member") == []
    assert await actions(portal) == ["sign_in_refused_no_role"]


async def test_a_sign_in_without_the_one_time_code_asks_for_one_more(portal: Portal) -> None:
    user = new_user(["qa-tester"])
    user.amr = ["pwd"]
    r = await sign_in(portal, user)
    assert r.status_code == 403
    assert "Sign in once more, with your one-time code." in r.text
    assert await actions(portal) == ["sign_in_refused_second_factor"]
    # The button asks the provider for a fresh sign-in, so its cookie cannot repeat the refusal.
    assert 'href="/auth/login?fresh=1"' in r.text
    login = await portal.http.get("/auth/login?fresh=1")
    user.amr = ["pwd", "otp"]
    code, state = portal.provider.approve(login.headers["location"], user)
    assert portal.provider.last_prompt == "login"
    assert (await portal.http.get(f"/auth/callback?code={code}&state={state}")).status_code == 303


async def test_other_refusals_and_failures_keep_the_plain_sign_in(portal: Portal) -> None:
    r = await sign_in(portal, new_user([]))
    assert 'href="/auth/login"' in r.text
    await sign_in(portal, new_user(["qa-tester"]))
    assert portal.provider.last_prompt is None


async def test_a_role_change_at_the_provider_is_written_and_audited(portal: Portal) -> None:
    user = new_user(["qa-tester"])
    await sign_in(portal, user)
    user.realm_roles = ["qa-lead"]
    await sign_in(portal, user)
    assert await rows(portal, "SELECT role FROM qapro.member") == [("test_lead",)]
    assert await actions(portal) == ["member_created", "signed_in", "role_changed", "signed_in"]
    detail = await rows(portal, "SELECT detail FROM qapro.audit_row WHERE action = 'role_changed'")
    assert detail[0][0] == {"old": "tester", "new": "test_lead"}


async def test_two_first_sign_ins_at_once_make_one_member(portal: Portal) -> None:
    """ARC-060: the advisory lock of the subject keeps two first sign-ins apart."""
    user = new_user(["qa-tester"])

    async def one() -> object:
        pkce = new_pkce()
        url = portal.oidc.authorization_url(state="s", nonce="n", challenge=pkce.challenge)
        code, _ = portal.provider.approve(url, user)
        result = await portal.oidc.finish_sign_in(code=code, verifier=pkce.verifier, nonce="n")
        return await complete_sign_in(
            portal.engine, result, require_otp=True, now=portal.clock(), user_agent=None, source_ip=None
        )

    outcomes = await asyncio.gather(one(), one(), one())
    assert all(isinstance(o, SignedIn) for o in outcomes)
    assert await rows(portal, "SELECT count(*) FROM qapro.member") == [(1,)]
    assert (await actions(portal)).count("member_created") == 1


# -- sessions ----------------------------------------------------------------------------------


async def test_twenty_idle_minutes_end_the_session(portal: Portal) -> None:
    await sign_in(portal, new_user(["qa-tester"]))
    portal.clock.advance(minutes=19)
    assert (await portal.http.get("/my-work")).status_code == 200
    portal.clock.advance(minutes=19)  # 19 minutes after the last use
    assert (await portal.http.get("/my-work")).status_code == 200
    portal.clock.advance(minutes=20, seconds=1)
    assert (await portal.http.get("/my-work")).status_code == 303


async def test_eight_hours_end_the_session_however_busy(portal: Portal) -> None:
    await sign_in(portal, new_user(["qa-tester"]))
    for _ in range(31):
        portal.clock.advance(minutes=15)
        assert (await portal.http.get("/my-work")).status_code == 200
    portal.clock.advance(minutes=15)  # 8 hours after the sign-in
    assert (await portal.http.get("/my-work")).status_code == 303


async def test_the_re_check_follows_a_new_role(portal: Portal) -> None:
    user = new_user(["qa-tester"])
    await sign_in(portal, user)
    first_refresh = (await rows(portal, "SELECT refresh_token FROM qapro.web_session"))[0][0]
    user.realm_roles = ["qa-admin"]
    portal.clock.advance(minutes=9)
    assert ">Members and audit<" not in (await portal.http.get("/my-work")).text  # not yet re-checked
    portal.clock.advance(minutes=1)
    page = await portal.http.get("/my-work")
    assert ">Members and audit<" in page.text
    assert await rows(portal, "SELECT role FROM qapro.member") == [("administrator",)]
    newest = (await rows(portal, "SELECT refresh_token FROM qapro.web_session"))[0][0]
    assert newest != first_refresh  # the newest refresh token is kept
    assert (await actions(portal))[-1] == "role_changed"


async def test_the_re_check_ends_a_session_that_lost_its_role(portal: Portal) -> None:
    user = new_user(["qa-tester"])
    await sign_in(portal, user)
    user.realm_roles = []
    portal.clock.advance(minutes=10)
    assert (await portal.http.get("/my-work")).status_code == 303
    assert (await actions(portal))[-1] == "session_ended_no_role"
    assert await rows(portal, "SELECT count(*) FROM qapro.web_session WHERE revoked_at IS NULL") == [(0,)]


async def test_a_refused_re_check_ends_the_session(portal: Portal) -> None:
    await sign_in(portal, new_user(["qa-tester"]))
    portal.provider.refuse_refresh = True
    portal.clock.advance(minutes=10)
    assert (await portal.http.get("/my-work", headers=JSON)).status_code == 401


async def test_two_sessions_with_different_roles_do_not_flip_the_member_row(portal: Portal) -> None:
    """IAM-051: only a sign-in or a re-check writes the role, so an older session cannot undo it."""
    user = new_user(["qa-tester"])
    async with portal.browser() as older:
        await sign_in(portal, user, http=older)
        user.realm_roles = ["qa-lead"]
        await sign_in(portal, user)  # a newer session, as test lead
        for _ in range(2):
            assert (await older.get("/my-work")).status_code == 200
            assert (await portal.http.get("/my-work")).status_code == 200
            assert await rows(portal, "SELECT role FROM qapro.member") == [("test_lead",)]
        # The older session acts on its own token until its re-check, and shows its own role.
        assert ">Members and audit<" not in (await older.get("/my-work")).text
        portal.clock.advance(minutes=10)
        assert ">Members and audit<" in (await older.get("/my-work")).text
    assert await rows(portal, "SELECT role FROM qapro.member") == [("test_lead",)]
    assert (await actions(portal)).count("role_changed") == 1


async def test_requests_that_meet_at_the_re_check_refresh_once(
    portal: Portal, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The claim of the re-check lets one request call the provider; the others go on (IAM-021).

    The three requests all read the session before any of them claims, so they really compete.
    """
    await sign_in(portal, new_user(["qa-tester"]))
    original = db_sessions.live
    all_read = asyncio.Barrier(3)

    async def live_then_wait(*args: Any, **kwargs: Any) -> Any:
        row = await original(*args, **kwargs)
        await asyncio.wait_for(all_read.wait(), timeout=5)
        return row

    monkeypatch.setattr(db_sessions, "live", live_then_wait)
    portal.provider.refresh_delay = 0.2
    portal.clock.advance(minutes=10)
    answers = await asyncio.gather(*(portal.http.get("/my-work") for _ in range(3)))
    assert [a.status_code for a in answers] == [200, 200, 200]
    assert portal.provider.refreshes == 1


async def test_a_change_from_another_origin_does_not_keep_the_session_alive(portal: Portal) -> None:
    """IAM-023 and IAM-030: the Origin is checked before the session is touched."""
    await sign_in(portal, new_user(["qa-tester"]))
    page = await portal.http.get("/my-work")
    seen = await rows(portal, "SELECT last_seen_at FROM qapro.web_session")
    portal.clock.advance(minutes=5)
    r = await portal.http.post("/auth/keepalive", headers={**csrf(page), "Origin": "https://qa.evil.example"})
    assert r.status_code == 403
    assert await rows(portal, "SELECT last_seen_at FROM qapro.web_session") == seen


async def test_a_request_meeting_end_access_is_refused(
    portal: Portal, owner_engine: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """IAM-052: access ending between the gate's read and its write still refuses that request."""
    await sign_in(portal, new_user(["qa-tester"]))
    original = db_members.by_id
    ended = False

    async def by_id_then_end_access(conn: Any, member_id: int, *, lock: bool = False) -> Any:
        nonlocal ended
        row = await original(conn, member_id, lock=lock)
        if not ended:
            ended = True
            with owner_engine.begin() as c:
                c.execute(text("UPDATE qapro.member SET state = 'ended', ended_at = now()"))
                c.execute(text("UPDATE qapro.web_session SET revoked_at = now()"))
        return row

    monkeypatch.setattr(db_members, "by_id", by_id_then_end_access)
    assert (await portal.http.get("/my-work", headers=JSON)).status_code == 401
    assert ended


async def test_get_requests_change_nothing(portal: Portal) -> None:
    """IAM-030: a GET writes nothing but the time of use, and the audit of a refused page."""
    await sign_in(portal, new_user(["qa-tester"], name="Mira Kovac", user_name="mira.kovac"))
    await sign_in(portal, new_user(["qa-admin"]))

    async def snapshot() -> list[Any]:
        return [
            await rows(portal, "SELECT * FROM qapro.member ORDER BY id"),
            await rows(
                portal,
                "SELECT id, member_id, roles, groups, csrf_token, id_token, refresh_token, created_at, "
                "roles_checked_at, expires_at, revoked_at FROM qapro.web_session ORDER BY id",
            ),
            await rows(portal, "SELECT * FROM qapro.audit_row WHERE action <> 'page_refused' ORDER BY id"),
        ]

    before = await snapshot()
    gets = [r.path for r in api_routes(portal.app) if "GET" in (r.methods or set()) and "{" not in r.path]
    assert {"/my-work", "/members", "/audit", "/guide"} <= set(gets)
    for path in gets:
        if path not in ("/auth/login", "/auth/callback"):  # they would replace the session cookie
            await portal.http.get(path)
            await portal.http.get(path, headers=JSON)
    assert await snapshot() == before


async def test_sign_out_after_the_session_went_idle_still_ends_it_at_the_provider(portal: Portal) -> None:
    """IAM-008: an idle session must not turn sign-out into a silent sign-in at the provider."""
    await sign_in(portal, new_user(["qa-tester"]))
    page = await portal.http.get("/my-work")
    portal.clock.advance(minutes=21)
    assert (await portal.http.get("/my-work", headers=JSON)).status_code == 401
    r = await portal.http.post("/auth/logout", headers=csrf(page))
    assert r.status_code == 200
    target = r.json()["redirect"]
    assert target.startswith("https://auth.example.test/realms/qapro/protocol/openid-connect/logout?")
    assert "id_token_hint=" in target
    assert await rows(portal, "SELECT count(*) FROM qapro.web_session WHERE revoked_at IS NULL") == [(0,)]
    assert (await actions(portal))[-1] == "signed_out"
    assert "qapro_session=" in r.headers["set-cookie"]  # deleted


async def test_sign_out_checks_the_origin_and_any_session_token(portal: Portal) -> None:
    await sign_in(portal, new_user(["qa-tester"]))
    page = await portal.http.get("/my-work")
    other_site = {**csrf(page), "Origin": "https://evil.example"}
    assert (await portal.http.post("/auth/logout", headers=other_site)).status_code == 403
    wrong_token = {**csrf(page), "X-QAPRO-CSRF": "x" * 43}
    assert (await portal.http.post("/auth/logout", headers=wrong_token)).status_code == 403
    assert (await portal.http.get("/my-work")).status_code == 200  # still signed in
    # Without any session, sign-out only sends the browser to the provider's sign-out.
    async with portal.browser() as fresh:
        r = await fresh.post("/auth/logout", headers={"Origin": ORIGIN, **JSON})
        assert r.status_code == 200
        assert "id_token_hint=" not in r.json()["redirect"]
        assert (
            await fresh.post("/auth/logout", headers={"Origin": "https://evil.example"})
        ).status_code == 403
    assert (await actions(portal)).count("signed_out") == 0


async def test_sign_out_revokes_the_session_and_goes_to_the_provider(portal: Portal) -> None:
    await sign_in(portal, new_user(["qa-tester"]))
    page = await portal.http.get("/my-work")
    r = await portal.http.post("/auth/logout", headers=csrf(page))
    assert r.status_code == 200
    target = r.json()["redirect"]
    assert target.startswith("https://auth.example.test/realms/qapro/protocol/openid-connect/logout?")
    assert "id_token_hint=" in target
    assert "post_logout_redirect_uri=https%3A%2F%2Fqapro.example.test%2F" in target
    assert (await actions(portal))[-1] == "signed_out"
    assert (await portal.http.get("/my-work", headers=JSON)).status_code == 401
    # The page after the provider's sign-out shows the button Sign in, without a loop.
    landing = await portal.http.get("/")
    assert landing.status_code == 200
    assert 'href="/auth/login"' in landing.text


# -- CSRF --------------------------------------------------------------------------------------


async def test_a_change_needs_the_header_and_the_origin(portal: Portal) -> None:
    await sign_in(portal, new_user(["qa-tester"]))
    page = await portal.http.get("/my-work")
    good = csrf(page)
    assert (await portal.http.post("/auth/keepalive", headers=good)).status_code == 204
    no_header = {k: v for k, v in good.items() if k != "X-QAPRO-CSRF"}
    assert (await portal.http.post("/auth/keepalive", headers=no_header)).status_code == 403
    no_origin = {k: v for k, v in good.items() if k != "Origin"}
    assert (await portal.http.post("/auth/keepalive", headers=no_origin)).status_code == 403
    other_site = {**good, "Origin": "https://evil.example"}
    r = await portal.http.post("/auth/keepalive", headers=other_site)
    assert r.status_code == 403
    assert r.json()["detail"] == "This page is out of date. Reload it and try again."
    wrong_token = {**good, "X-QAPRO-CSRF": "x" * 43}
    assert (await portal.http.post("/auth/keepalive", headers=wrong_token)).status_code == 403


# -- rights ------------------------------------------------------------------------------------


async def test_a_page_the_role_does_not_open_is_refused_and_audited(portal: Portal) -> None:
    await sign_in(portal, new_user(["qa-viewer"], name="Daniel Reyes", user_name="daniel.reyes"))
    page = await portal.http.get("/members")
    assert page.status_code == 403
    assert "You may not open this page" in page.text
    assert "This page needs the role test lead or administrator. You are a viewer." in page.text
    r = await portal.http.get("/my-work", headers=JSON)
    assert r.status_code == 403
    assert r.json()["detail"] == "This page needs the role tester, test lead or administrator."
    detail = await rows(
        portal, "SELECT detail FROM qapro.audit_row WHERE action = 'page_refused' ORDER BY id"
    )
    assert detail[0][0] == {"path": "/members", "needs": "the role test lead or administrator"}


async def test_a_test_lead_sees_members_but_not_the_audit(portal: Portal) -> None:
    await sign_in(portal, new_user(["qa-lead"], name="Mira Kovač", user_name="mira.kovac"))
    page = await portal.http.get("/members")
    assert page.status_code == 200
    assert "Mira Kovač" in page.text
    assert "Latest changes" not in page.text
    assert (await portal.http.get("/audit")).status_code == 403


# -- ending access -----------------------------------------------------------------------------


async def test_a_test_lead_ends_the_access_of_a_tester(portal: Portal) -> None:
    tester = new_user(["qa-tester"], name="Omar Siddiqui", user_name="omar.siddiqui")
    async with portal.browser() as tester_browser:
        await sign_in(portal, tester, http=tester_browser)
        assert (await tester_browser.get("/my-work")).status_code == 200

        await sign_in(portal, new_user(["qa-lead"], name="Mira Kovač", user_name="mira.kovac"))
        page = await portal.http.get("/members")
        assert "End the access of Omar Siddiqui?" in page.text
        tester_id = (await rows(portal, "SELECT id FROM qapro.member WHERE user_name = 'omar.siddiqui'"))[0][
            0
        ]
        r = await portal.http.post(f"/members/{tester_id}/end-access", headers=csrf(page))
        assert r.status_code == 200
        assert r.json() == {"detail": "The access of Omar Siddiqui has ended."}

        # Every session of the tester ends at once: the rows are revoked, not only refused later.
        live = await rows(
            portal,
            "SELECT count(*) FROM qapro.web_session WHERE member_id = :i AND revoked_at IS NULL",
            i=tester_id,
        )
        assert live == [(0,)]
        ended = await rows(portal, "SELECT detail FROM qapro.audit_row WHERE action = 'access_ended'")
        assert ended[0][0]["sessions_ended"] == 1
        assert (await tester_browser.get("/my-work")).status_code == 303
        # A sign-in of an ended member is refused, with its sentence, and audited (IAM-053).
        refused = await sign_in(portal, tester, http=tester_browser)
        assert refused.status_code == 403
        assert "Your access to the portal has ended. Ask your test lead." in refused.text

    assert (await actions(portal))[-2:] == ["access_ended", "sign_in_refused_ended"]
    state = await rows(
        portal, "SELECT state, ended_at IS NOT NULL FROM qapro.member WHERE id = :i", i=tester_id
    )
    assert state == [("ended", True)]
    again = await portal.http.post(f"/members/{tester_id}/end-access", headers=csrf(page))
    assert again.status_code == 409
    assert again.json()["detail"] == "The access of Omar Siddiqui has already ended."


async def test_only_a_tester_can_be_ended_and_never_oneself(portal: Portal) -> None:
    viewer = new_user(["qa-viewer"], name="Daniel Reyes", user_name="daniel.reyes")
    async with portal.browser() as b:
        await sign_in(portal, viewer, http=b)
    await sign_in(portal, new_user(["qa-admin"], name="Sara Ilić", user_name="sara.ilic"))
    page = await portal.http.get("/members")
    assert "End the access of" not in page.text
    ids = dict(await rows(portal, "SELECT user_name, id FROM qapro.member"))
    r = await portal.http.post(f"/members/{ids['daniel.reyes']}/end-access", headers=csrf(page))
    assert r.status_code == 409
    assert r.json()["detail"].startswith("Only the access of a tester can be ended here.")
    r = await portal.http.post(f"/members/{ids['sara.ilic']}/end-access", headers=csrf(page))
    assert r.json()["detail"] == "You cannot end your own access."
    r = await portal.http.post("/members/99999/end-access", headers=csrf(page))
    assert r.json()["detail"] == "This member does not exist."


async def test_a_tester_cannot_end_access(portal: Portal) -> None:
    await sign_in(portal, new_user(["qa-tester"]))
    page = await portal.http.get("/my-work")
    r = await portal.http.post("/members/1/end-access", headers=csrf(page))
    assert r.status_code == 403
    assert (await rows(portal, "SELECT state FROM qapro.member")) == [("active",)]


# -- the audit ---------------------------------------------------------------------------------


async def test_the_administrator_reads_the_audit_with_filters(portal: Portal) -> None:
    await sign_in(portal, new_user(["qa-admin"], name="Sara Ilić", user_name="sara.ilic"))
    members_page = await portal.http.get("/members")
    assert "Latest changes" in members_page.text
    assert "Signed in for the first time, as administrator." in members_page.text
    page = await portal.http.get("/audit")
    assert page.status_code == 200
    assert "Signed in." in page.text
    assert "UTC" in page.text
    only_members = await portal.http.get("/audit?area=members")
    assert "Signed in for the first time" in only_members.text
    assert '<td class="pe-3 qa-wrap">Signed in.</td>' not in only_members.text
    other_day = await portal.http.get("/audit?day=2001-01-01")
    assert "No change matches." in other_day.text
    broken = await portal.http.get("/audit?day=yesterday&member=x&area=nothing")
    assert broken.status_code == 200
    for odd in ("%C2%B2", "9" * 30, "-1"):
        assert (await portal.http.get(f"/audit?member={odd}")).status_code == 200, odd


async def test_a_name_with_markup_is_shown_as_text(portal: Portal) -> None:
    await sign_in(portal, new_user(["qa-admin"], name="<script>alert(1)</script>", user_name="x"))
    page = await portal.http.get("/members")
    assert "<script>alert(1)</script>" not in page.text
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in page.text


async def test_a_member_ended_outside_the_portal_loses_a_live_session(
    portal: Portal, owner_engine: Engine
) -> None:
    """IAM-043: the gate reads the member's state on every request, whatever the session rows say."""
    await sign_in(portal, new_user(["qa-tester"]))
    assert (await portal.http.get("/my-work")).status_code == 200
    with owner_engine.begin() as conn:
        conn.execute(text("UPDATE qapro.member SET state = 'ended', ended_at = now()"))
    assert (await portal.http.get("/my-work")).status_code == 303
    revoked = await rows(portal, "SELECT count(*) FROM qapro.web_session WHERE revoked_at IS NOT NULL")
    assert revoked == [(1,)]
