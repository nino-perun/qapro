"""Browser check of slice 1 (QA-030 to QA-032).

A small server runs the portal on the test database, with the fake provider and a fake clock, so the
check needs no lab installation. Headless Chromium drives the pages of slice 1 for each role, at
1,360 and 390 pixels, and checks that:

1. each journey works end to end: sign-in, the top bar, every page of the role, End access, the
   audit filters, sign-out, and sign-out after the session went idle;
2. at 390 pixels no page scrolls sideways;
3. every control is reached with Tab, and the ones that act work with the keyboard;
4. each refusal shows its sentence: a page the role does not open, a sign-in without a role, and a
   sign-in without the one-time code, whose next sign-in asks the provider for a fresh one.

Run from the repository root with the test database up: ``make browser-check``.
"""

# The imports of the portal follow the path set below, so they sit after it.
# ruff: noqa: E402

from __future__ import annotations

import asyncio
import os
import shutil
import socket
import ssl
import sys
import tempfile
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import uvicorn
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID
from playwright.sync_api import Browser, Page, Request, sync_playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeout
from sqlalchemy import create_engine, text
from tests.fakes.provider import CLIENT_ID, CLIENT_SECRET, ISSUER, FakeProvider, User, new_user
from tests.integration.conftest import _app_url, _owner_url

from qapro.auth.oidc import OidcClient
from qapro.config.settings import load_settings
from qapro.db import migrate
from qapro.db.engine import build_engine
from qapro.db.urls import sqlalchemy_url
from qapro.web.app import create_app

WIDTHS = (1360, 390)
PROVIDER_HOST = urlsplit(ISSUER).hostname


@dataclass
class Clock:
    now: datetime = field(default_factory=lambda: datetime.now(UTC).replace(microsecond=0))

    def __call__(self) -> datetime:
        return self.now

    def advance(self, **kwargs: float) -> None:
        self.now += timedelta(**kwargs)


class Server:
    """The portal on a free local port, in a thread with its own event loop."""

    def __init__(self, app_url: str, provider: FakeProvider, clock: Clock) -> None:
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        self.origin = f"http://127.0.0.1:{self.port}"
        self._app_url = app_url
        self._provider = provider
        self._clock = clock
        self._server: uvicorn.Server | None = None
        self._thread = threading.Thread(target=lambda: asyncio.run(self._serve()), daemon=True)

    async def _serve(self) -> None:
        engine = build_engine(self._app_url)
        http = self._provider.client()
        oidc = OidcClient(
            issuer=ISSUER,
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            redirect_uri=f"{self.origin}/auth/callback",
            http=http,
        )
        await oidc.discover()
        settings = load_settings(
            {
                "QAPRO_PUBLIC_ORIGIN": self.origin,
                "QAPRO_DATABASE_URL": "postgresql://unused@127.0.0.1/unused_test",
                "QAPRO_OIDC_ISSUER": ISSUER,
                "QAPRO_OIDC_CLIENT_SECRET": CLIENT_SECRET,
                "QAPRO_SESSION_SECRET": "session-secret-for-the-browser-check-" + "x" * 8,
                "QAPRO_INSECURE_COOKIES": "true",
            }
        )
        app = create_app(settings, engine, oidc, clock=self._clock)
        config = uvicorn.Config(app, host="127.0.0.1", port=self.port, log_level="warning", access_log=False)
        self._server = uvicorn.Server(config)
        try:
            await self._server.serve()
        finally:
            await http.aclose()
            await engine.dispose()

    def start(self) -> None:
        self._thread.start()
        for _ in range(100):
            if self._server is not None and self._server.started:
                return
            time.sleep(0.05)
        raise RuntimeError("The portal did not start.")

    def stop(self) -> None:
        if self._server is not None:
            self._server.should_exit = True
        self._thread.join(timeout=10)


class Check:
    def __init__(self) -> None:
        self.failures: list[str] = []
        self.passed = 0

    def that(self, ok: bool, what: str) -> None:
        if ok:
            self.passed += 1
        else:
            self.failures.append(what)
            print(f"FAILED  {what}")


class Provider:
    """The provider's two browser pages, on a local HTTPS server that the browser reaches by its name.

    Sign-in approves the user of the moment and sends the browser back with a code; sign-out records
    its query and sends the browser to the address the portal named. The token calls of the portal go
    to the same FakeProvider through its own transport.
    """

    def __init__(self, fake: FakeProvider, origin: str, workdir: Path) -> None:
        self.fake = fake
        self.origin = origin
        self.user: User | None = None
        self.sign_ins = 0
        self.sign_outs: list[dict[str, list[str]]] = []
        cert, key = _self_signed(workdir)
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(cert, key)
        provider = self

        class Pages(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                url = f"https://{PROVIDER_HOST}{self.path}"
                parts = urlsplit(url)
                query = parse_qs(parts.query)
                if parts.path.endswith("/protocol/openid-connect/auth") and provider.user is not None:
                    provider.sign_ins += 1
                    code, state = provider.fake.approve(url, provider.user)
                    self._redirect(f"{provider.origin}/auth/callback?code={code}&state={state}")
                elif parts.path.endswith("/protocol/openid-connect/logout"):
                    provider.sign_outs.append(query)
                    self._redirect(query["post_logout_redirect_uri"][0])
                else:
                    self.send_response(404)
                    self.end_headers()

            def _redirect(self, target: str) -> None:
                self.send_response(302)
                self.send_header("location", target)
                self.end_headers()

            def log_message(self, format: str, *args: Any) -> None:
                pass

        self._http = ThreadingHTTPServer(("127.0.0.1", 0), Pages)
        self._http.socket = tls.wrap_socket(self._http.socket, server_side=True)
        self.port = self._http.server_address[1]
        threading.Thread(target=self._http.serve_forever, daemon=True).start()

    def stop(self) -> None:
        self._http.shutdown()


def _self_signed(workdir: Path) -> tuple[Path, Path]:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, PROVIDER_HOST or "provider")])
    now = datetime.now(UTC)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=5))
        .not_valid_after(now + timedelta(days=1))
        .sign(key, hashes.SHA256())
    )
    cert_path, key_path = workdir / "provider.crt", workdir / "provider.key"
    cert_path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    key_path.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
        )
    )
    return cert_path, key_path


class Run:
    def __init__(
        self, browser: Browser, server: Server, provider: Provider, clock: Clock, check: Check
    ) -> None:
        self.browser = browser
        self.server = server
        self.provider = provider
        self.clock = clock
        self.check = check
        self.outside: list[str] = []
        self.errors: list[str] = []

    def page(self, width: int) -> Page:
        # The provider's certificate is made by this script, so the context accepts it.
        context = self.browser.new_context(viewport={"width": width, "height": 900}, ignore_https_errors=True)

        def outside(request: Request) -> None:
            host = urlsplit(request.url).hostname
            if not request.url.startswith(self.server.origin) and host != PROVIDER_HOST:
                self.outside.append(request.url)

        context.on("request", outside)
        page = context.new_page()
        page.on("pageerror", lambda e: self.errors.append(f"{page.url}: {e}"))
        # A refused page answers 403 on purpose; any other failed load, or a script error, is a fault.
        page.on(
            "console",
            lambda m: (
                self.errors.append(f"{page.url}: {m.text}")
                if m.type == "error" and not m.text.startswith("Failed to load resource")
                else None
            ),
        )
        page.on(
            "response",
            lambda r: (
                self.errors.append(f"{r.status} {r.url}")
                if r.status >= 400 and r.request.resource_type != "document"
                else None
            ),
        )
        return page

    # -- the parts of a journey -------------------------------------------------------------------

    def sign_in(self, page: Page, user: User, label: str) -> None:
        self.provider.user = user
        page.goto(self.server.origin + "/")
        button = page.get_by_role("link", name="Sign in")
        button.focus()
        page.keyboard.press("Enter")  # the sign-in by keyboard
        self.check.that(signed_in(page), f"{label}: signed in")

    def no_sideways_scroll(self, page: Page, label: str) -> None:
        wide = page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
        self.check.that(not wide, f"{label}: {urlsplit(page.url).path} does not scroll sideways")

    def tab_reaches_every_control(self, page: Page, label: str) -> None:
        keys = page.evaluate(
            """() => Array.from(document.querySelectorAll('a[href], button, input, select, textarea'))
                .filter(e => e.getClientRects().length > 0 && !e.disabled && !e.closest('dialog'))
                .map((e, i) => { e.dataset.qaCheck = String(i); return String(i); })"""
        )
        page.evaluate("() => { if (document.activeElement) document.activeElement.blur(); }")
        seen: set[str] = set()
        for _ in range(len(keys) + 3):
            page.keyboard.press("Tab")
            seen.add(
                page.evaluate(
                    "() => (document.activeElement && document.activeElement.dataset.qaCheck) || ''"
                )
            )
        missing = set(keys) - seen
        self.check.that(
            not missing, f"{label}: Tab reaches all {len(keys)} controls of {urlsplit(page.url).path}"
        )

    def open_menu_if_narrow(self, page: Page, width: int, label: str) -> None:
        if width >= 768:
            return
        menu = page.locator("[data-qa-menu]")
        self.check.that(menu.is_visible(), f"{label}: the menu button shows at {width} pixels")
        menu.focus()
        page.keyboard.press("Enter")
        self.check.that(menu.get_attribute("aria-expanded") == "true", f"{label}: the menu opens by keyboard")

    def top_bar(self, page: Page, width: int, expected: list[str], label: str) -> None:
        self.open_menu_if_narrow(page, width, label)
        found = [t.strip() for t in page.locator("#qaNavLinks .nav-link").all_inner_texts()]
        self.check.that(found == expected, f"{label}: the top bar is {expected} (found {found})")

    def visit_each(self, page: Page, paths: list[str], label: str) -> None:
        for path in paths:
            response = page.goto(self.server.origin + path)
            self.check.that(response is not None and response.status == 200, f"{label}: {path} opens")
            self.no_sideways_scroll(page, label)
            self.tab_reaches_every_control(page, label)

    def refused(self, page: Page, path: str, sentence: str, label: str) -> None:
        response = page.goto(self.server.origin + path)
        self.check.that(response is not None and response.status == 403, f"{label}: {path} is refused")
        self.check.that(
            sentence in page.inner_text("main"), f"{label}: the refusal of {path} says {sentence!r}"
        )
        self.no_sideways_scroll(page, label)

    def sign_out(self, page: Page, label: str, *, expect_hint: bool = True) -> None:
        before = len(self.provider.sign_outs)
        sign_ins = self.provider.sign_ins
        button = page.locator("[data-qa-sign-out]")
        if not button.is_visible():
            self.open_menu_if_narrow(page, 390, label)
        button.focus()
        with page.expect_navigation():
            page.keyboard.press("Enter")
        page.wait_for_load_state()
        reached = len(self.provider.sign_outs) == before + 1
        self.check.that(reached, f"{label}: sign-out reaches the provider's sign-out")
        if reached and expect_hint:
            self.check.that(
                "id_token_hint" in self.provider.sign_outs[-1], f"{label}: sign-out names the ID token"
            )
        self.check.that(self.provider.sign_ins == sign_ins, f"{label}: sign-out does not sign in again")
        self.check.that(
            page.get_by_role("link", name="Sign in").count() == 1
            and page.locator("[data-qa-sign-out]").count() == 0,
            f"{label}: sign-out lands on the sign-in page",
        )


def signed_in(page: Page) -> bool:
    """The redirects of a sign-in end on a page with the top bar."""
    try:
        page.wait_for_selector("[data-qa-sign-out]", timeout=10_000)
    except PlaywrightTimeout:
        return False
    return True


# -- the journeys ----------------------------------------------------------------------------------


def journeys(run: Run, width: int, reset: Callable[[], None]) -> None:
    reset()
    w = f"{width}px"
    admin = new_user(["qa-admin"], name="Ana Petrovska", user_name="ana.petrovska")
    lead = new_user(["qa-lead"], name="Mira Kovač", user_name="mira.kovac")
    tester = new_user(["qa-tester"], name="Omar Siddiqui", user_name="omar.siddiqui")
    viewer = new_user(["qa-viewer"], name="Daniel Reyes", user_name="daniel.reyes")

    # The tester: My work and the guide; Members and audit are refused with their sentence.
    page = run.page(width)
    run.sign_in(page, tester, f"{w} tester")
    run.check.that(urlsplit(page.url).path == "/my-work", f"{w} tester: lands on My work")
    run.top_bar(page, width, ["My work", "How it works"], f"{w} tester")
    run.visit_each(page, ["/my-work", "/guide"], f"{w} tester")
    run.refused(page, "/members", "This page needs the role test lead or administrator.", f"{w} tester")
    run.sign_out(page, f"{w} tester")
    page.context.close()

    # The viewer: the guide only.
    page = run.page(width)
    run.sign_in(page, viewer, f"{w} viewer")
    run.check.that(urlsplit(page.url).path == "/guide", f"{w} viewer: lands on the guide")
    run.top_bar(page, width, ["How it works"], f"{w} viewer")
    run.visit_each(page, ["/guide"], f"{w} viewer")
    run.refused(
        page, "/my-work", "This page needs the role tester, test lead or administrator.", f"{w} viewer"
    )
    run.sign_out(page, f"{w} viewer")
    page.context.close()

    # The test lead: Members, and End access of the tester, by keyboard, behind the dialog.
    page = run.page(width)
    run.sign_in(page, lead, f"{w} test lead")
    run.top_bar(page, width, ["My work", "Members and audit", "How it works"], f"{w} test lead")
    run.visit_each(page, ["/my-work", "/members", "/guide"], f"{w} test lead")
    run.refused(page, "/audit", "This page needs the role administrator.", f"{w} test lead")
    page.goto(run.server.origin + "/members")
    end = page.get_by_role("button", name="End access")
    run.check.that(end.count() == 1, f"{w} test lead: End access shows for the tester only")
    end.focus()
    page.keyboard.press("Enter")
    dialog = page.locator("[data-qa-dialog]")
    run.check.that(dialog.is_visible(), f"{w} test lead: End access asks first")
    run.check.that(
        "End the access of Omar Siddiqui?" in dialog.inner_text(),
        f"{w} test lead: the dialog names the tester",
    )
    page.keyboard.press("Escape")
    run.check.that(not dialog.is_visible(), f"{w} test lead: Escape closes the dialog")
    run.check.that("Access ended" not in page.inner_text("main"), f"{w} test lead: Escape ends nothing")
    end.focus()
    page.keyboard.press("Enter")
    page.keyboard.press("Tab")  # from Cancel to End the access
    with page.expect_navigation():
        page.keyboard.press("Enter")
    page.wait_for_load_state()
    run.check.that("Access ended" in page.inner_text("main"), f"{w} test lead: End access works by keyboard")
    run.no_sideways_scroll(page, f"{w} test lead")
    run.sign_out(page, f"{w} test lead")
    page.context.close()

    # The ended tester is refused at the next sign-in, with the sentence.
    page = run.page(width)
    run.provider.user = tester
    page.goto(run.server.origin + "/auth/login")
    page.wait_for_load_state()
    run.check.that(
        "Your access to the portal has ended. Ask your test lead." in page.inner_text("main"),
        f"{w} ended tester: the refusal says so",
    )
    page.context.close()

    # The administrator: the audit and its filters.
    page = run.page(width)
    run.sign_in(page, admin, f"{w} administrator")
    run.top_bar(page, width, ["My work", "Members and audit", "How it works"], f"{w} administrator")
    run.visit_each(page, ["/my-work", "/members", "/audit", "/guide"], f"{w} administrator")
    page.goto(run.server.origin + "/audit")
    page.select_option("#auditArea", index=1)
    page.get_by_role("button", name="Show").focus()
    with page.expect_navigation():
        page.keyboard.press("Enter")
    run.check.that("area=" in page.url, f"{w} administrator: the audit filter works by keyboard")
    run.check.that(
        " UTC" not in page.inner_text("tbody"), f"{w} administrator: audit times sit under 'Time, UTC'"
    )
    run.no_sideways_scroll(page, f"{w} administrator")

    # Sign-out after the session went idle still ends the provider's session (IAM-008).
    run.clock.advance(minutes=21)
    run.sign_out(page, f"{w} administrator after 21 idle minutes")
    page.context.close()

    # A sign-in without a role, and one without the one-time code.
    page = run.page(width)
    run.provider.user = new_user([], name="Lea Novak", user_name="lea.novak")
    page.goto(run.server.origin + "/auth/login")
    page.wait_for_load_state()
    run.check.that(
        "Your account has no role in the portal. Ask your test lead." in page.inner_text("main"),
        f"{w} no role: the refusal says so",
    )
    run.no_sideways_scroll(page, f"{w} no role")
    no_code = new_user(["qa-tester"], name="Ivan Ilievski", user_name="ivan.ilievski")
    no_code.amr = ["pwd"]
    run.provider.user = no_code
    page.goto(run.server.origin + "/auth/login")
    page.wait_for_load_state()
    run.check.that(
        "Sign in once more, with your one-time code." in page.inner_text("main"),
        f"{w} no code: the refusal says so",
    )
    no_code.amr = ["pwd", "otp"]
    button = page.get_by_role("link", name="Sign in")
    button.focus()
    page.keyboard.press("Enter")
    run.check.that(signed_in(page), f"{w} no code: the fresh sign-in works")
    run.check.that(run.provider.fake.last_prompt == "login", f"{w} no code: the next sign-in is a fresh one")
    page.context.close()


def main() -> int:
    owner_url = _owner_url()
    app_url = _app_url(owner_url)
    owner = create_engine(sqlalchemy_url(owner_url))
    with owner.begin() as conn:
        conn.execute(text("DROP SCHEMA IF EXISTS qapro CASCADE"))
    migrate.upgrade(owner_url)

    def reset() -> None:
        with owner.begin() as conn:
            conn.execute(
                text("TRUNCATE qapro.audit_row, qapro.web_session, qapro.member RESTART IDENTITY CASCADE")
            )

    fake = FakeProvider()
    clock = Clock()
    server = Server(app_url, fake, clock)
    server.start()
    workdir = Path(tempfile.mkdtemp(prefix="qapro-browser-check-"))
    provider = Provider(fake, server.origin, workdir)
    check = Check()
    env: dict[str, Any] = {k: v for k, v in os.environ.items() if k != "DISPLAY"}  # QA-031
    try:
        with sync_playwright() as pw:
            # The provider's name leads to its local pages; nothing else resolves differently.
            rule = f"MAP {PROVIDER_HOST} 127.0.0.1:{provider.port}"
            browser = pw.chromium.launch(headless=True, env=env, args=[f"--host-resolver-rules={rule}"])
            run = Run(browser, server, provider, clock, check)
            for width in WIDTHS:
                journeys(run, width, reset)
            browser.close()
        check.that(not run.outside, f"no request leaves the portal: {run.outside[:3]}")
        check.that(not run.errors, f"no script error or console error: {run.errors[:3]}")
    finally:
        provider.stop()
        server.stop()
        owner.dispose()
        shutil.rmtree(workdir, ignore_errors=True)
    print(f"\n{check.passed} checks passed, {len(check.failures)} failed.")
    for f in check.failures:
        print(f"  failed: {f}")
    return 0 if not check.failures else 1


if __name__ == "__main__":
    sys.exit(main())
