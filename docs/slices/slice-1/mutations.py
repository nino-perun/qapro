"""Mutation check of slice 1 (QA-020, QA-021).

Each mutation undoes one rule in the code. The script applies it, runs the unit and integration
tests, confirms that at least one test fails, and restores the file. Run from the repository root
with the test database up (tools/test-db.sh):

    set -a; . ./.test-db.env; set +a
    .venv/bin/python docs/slices/slice-1/mutations.py
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "src" / "qapro"

# (file, text to find, replacement, the rule it undoes)
MUTATIONS: list[tuple[str, str, str, str]] = [
    (
        "config/settings.py",
        'problems.append(f"{key} is not a setting',
        'pass  # (f"{key} is not a setting',
        "ARC-031 unknown variable",
    ),
    (
        "config/settings.py",
        'problems.append(f"{key} is present but empty.")\n            continue',
        "continue",
        "ARC-032 empty is not absent",
    ),
    (
        "config/settings.py",
        "return \"Secret('**********')\"",
        'return f"Secret({self._value!r})"',
        "ARC-035 redacted secret",
    ),
    (
        "config/settings.py",
        "if present and len(present) != len(group):",
        "if False:",
        "ARC-036 settings together",
    ),
    (
        "config/settings.py",
        'len(values["SESSION_SECRET"]) < MIN_SESSION_SECRET',
        "False",
        "session secret length",
    ),
    (
        "auth/rights.py",
        "Right.MANAGE_MEMBERS: frozenset({Role.ADMINISTRATOR}),",
        "Right.MANAGE_MEMBERS: frozenset({Role.ADMINISTRATOR, Role.TEST_LEAD}),",
        "rights table",
    ),
    (
        "auth/rights.py",
        "Right.END_ACCESS: frozenset({Role.ADMINISTRATOR, Role.TEST_LEAD}),",
        "Right.END_ACCESS: frozenset(Role),",
        "IAM-052 who ends access",
    ),
    ("auth/rights.py", "for role in _ORDER:", "for role in reversed(_ORDER):", "IAM-040 highest role wins"),
    ("auth/oidc.py", "                issuer=self._issuer,\n", "", "IAM-003 issuer"),
    ("auth/oidc.py", "if azp is not None and azp != self._client_id:", "if False:", "IAM-003 azp"),
    ("auth/oidc.py", 'if id_claims.get("nonce") != nonce:', "if False:", "IAM-003 nonce"),
    (
        "auth/oidc.py",
        "CLOCK_SKEW_SECONDS: Final = 30",
        "CLOCK_SKEW_SECONDS: Final = 300",
        "IAM-003 30 seconds of skew",
    ),
    ("auth/oidc.py", 'if claims.get("sub") != subject:', "if False:", "IAM-004 access token subject"),
    ("auth/oidc.py", "if alg not in ALLOWED_ALGORITHMS:", "if False:", "allowed algorithms"),
    ("auth/oidc.py", 'if doc.get("issuer") != self._issuer:', "if False:", "discovery issuer"),
    (
        "auth/oidc.py",
        '"code_challenge_method": "S256",',
        '"code_challenge_method": "plain",',
        "IAM-001 PKCE S256",
    ),
    (
        "auth/signing.py",
        "if not 0 <= now - flow.issued_at <= FLOW_MAX_AGE_SECONDS:",
        "if False:",
        "IAM-002 ten minutes",
    ),
    ("auth/signing.py", "if not hmac.compare_digest(mac, expected):", "if False:", "IAM-002 signature"),
    ("auth/signing.py", 'path.startswith("//")', "False", "next path stays on the portal"),
    ("db/sessions.py", "        web_session.c.last_seen_at > now - idle,\n", "", "IAM-021 idle in the query"),
    (
        "db/sessions.py",
        "        web_session.c.expires_at > now,\n        web_session.c.last_seen_at",
        "        web_session.c.last_seen_at",
        "IAM-021 absolute end in the query",
    ),
    (
        "db/sessions.py",
        "        web_session.c.revoked_at.is_(None),\n        web_session.c.expires_at",
        "        web_session.c.expires_at",
        "revoked session",
    ),
    (
        "auth/sessions.py",
        "ABSOLUTE: Final = timedelta(hours=8)",
        "ABSOLUTE: Final = timedelta(hours=9)",
        "IAM-021 eight hours",
    ),
    (
        "auth/sessions.py",
        "IDLE: Final = timedelta(minutes=20)",
        "IDLE: Final = timedelta(minutes=25)",
        "IAM-021 twenty minutes",
    ),
    ("auth/gate.py", "now - s.roles_checked_at >= auth_sessions.RECHECK", "False", "IAM-021 re-check"),
    (
        "auth/gate.py",
        "    if role is None:\n        await _end(",
        "    if False:\n        await _end(",
        "IAM-024 no role ends the session",
    ),
    (
        "auth/gate.py",
        "            if member.role != role.value:\n                locked",
        "            if False:\n                locked",
        "IAM-051 a re-check writes the member's role",
    ),
    (
        "auth/gate.py",
        'if member is None or member.state != "active":',
        "if member is None:",
        "IAM-043 ended member",
    ),
    (
        "auth/gate.py",
        "        except (SignInFailed, ProviderUnavailable) as exc:",
        "        except ZeroDivisionError as exc:",
        "IAM-024 failed re-check",
    ),
    (
        "db/sessions.py",
        '        values["refresh_token"] = refresh_token',
        "        pass",
        "IAM-021 newest refresh token",
    ),
    (
        "auth/csrf.py",
        '    return origin.rstrip("/") == public_origin.rstrip("/")',
        "    return True",
        "IAM-030 origin",
    ),
    (
        "auth/csrf.py",
        'return hmac.compare_digest(header_token.encode("utf-8"), session_token.encode("utf-8"))',
        "return True",
        "IAM-030 token",
    ),
    ("web/deps.py", "        if not grants(result.role, right):", "        if False:", "IAM-043 right"),
    (
        "web/deps.py",
        "            async with c.engine.begin() as conn:\n                await audit.insert(",
        "            async with c.engine.connect() as conn:\n                await audit.insert(",
        "ARC-041 refusal keeps its audit row",
    ),
    (
        "auth/signin.py",
        'if member is not None and member.state == "ended":',
        "if False:",
        "IAM-053 ended member cannot sign in",
    ),
    (
        "auth/signin.py",
        "if require_otp and OTP_AMR not in identity.amr:",
        "if False:",
        "IAM-005 one-time code",
    ),
    (
        "auth/signin.py",
        "            if member.role != role.value:\n",
        "            if False:\n",
        "IAM-051 role follows the token",
    ),
    (
        "auth/signin.py",
        "        await members.lock_subject(conn, identity.subject)\n",
        "",
        "ARC-060 two first sign-ins",
    ),
    (
        "auth/signin.py",
        "        if role is None:\n            await audit.insert(",
        "        if False:\n            await audit.insert(",
        "IAM-007 no role",
    ),
    (
        "domain/members.py",
        "        if target.role not in ENDABLE_ROLES:",
        "        if False:",
        "IAM-052 only testers",
    ),
    ("domain/members.py", "        if target.id == actor.member_id:", "        if False:", "not oneself"),
    (
        "domain/members.py",
        "        ended = await sessions.revoke_member(conn, target.id, now=now)",
        "        ended = 0",
        "IAM-052 sessions end at once",
    ),
    ("domain/members.py", '        if target.state != "active":', "        if False:", "already ended"),
    (
        "web/routes/auth.py",
        '    signed_in.delete_cookie(auth_sessions.FLOW_COOKIE, path="/auth")\n',
        "",
        "IAM-002 cookie deleted",
    ),
    (
        "web/routes/auth.py",
        "if not code or not state or not secrets.compare_digest(state, flow.state):",
        "if not code:",
        "state matches",
    ),
    (
        "web/errors.py",
        'if request.method == "GET" and wants_html(request):',
        "if False:",
        "ARC-044 navigation redirects",
    ),
    (
        "web/nav.py",
        'NavItem("members", "Members and audit", "/members", Right.END_ACCESS),',
        'NavItem("members", "Members and audit", "/members", Right.SIGNED_IN),',
        "IAM-045 top bar",
    ),
    ("web/render.py", "        undefined=StrictUndefined,\n", "", "misspelt variable"),
    (
        "web/render.py",
        "autoescape=select_autoescape(default=True, default_for_string=True),",
        "autoescape=False,",
        "autoescape",
    ),
    (
        "web/app.py",
        "            response.headers.setdefault(name, value)",
        "            pass",
        "ARC-070 headers",
    ),
    (
        "db/migrations/versions/0001_members_sessions_audit.py",
        'op.execute(f"GRANT SELECT, INSERT ON TABLE {SCHEMA}.audit_row TO {APP}")',
        'op.execute(f"GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE {SCHEMA}.audit_row TO {APP}")',
        "DM-003 written once",
    ),
    (
        "db/audit.py",
        "    await conn.execute(audit_row.insert().values(**values))",
        "    pass",
        "IAM-060 the audit row",
    ),
    (
        "domain/audit.py",
        'c.ROLE_CHANGED: lambda d, s: (\n        f"Changed the role',
        'c.ROLE_CHANGED + "x": lambda d, s: (\n        f"Changed the role',
        "IAM-062 a sentence for every code",
    ),
    (
        "web/routes/members.py",
        "member.isascii() and member.isdigit() and len(member) <= 18",
        "member.isdigit()",
        "audit filter takes ASCII digits only",
    ),
    (
        "auth/oidc.py",
        "if groups is not None and not isinstance(groups, list):",
        "if False:",
        "IAM-012 groups claim is a list",
    ),
    ("web/logs.py", "    portal.setLevel(level)\n", "", "ARC-080 INFO lines reach the log"),
    # The independent review (QA-040), each fix with its regression test.
    (
        "web/routes/auth.py",
        "            s = await db_sessions.find(conn, h)",
        "            s = await db_sessions.live(conn, h, now=now, idle=auth_sessions.IDLE)",
        "IAM-008 sign-out ends an idle session at the provider",
    ),
    (
        "web/errors.py",
        "        # find the session's ID token, so the provider's session ends too (IAM-008).\n"
        "        return response",
        '        response.delete_cookie("qapro_session", path="/")\n        return response',
        "IAM-008 a 401 keeps the cookie that sign-out needs",
    ),
    (
        "web/routes/auth.py",
        "                    raise CsrfRefused()\n                id_token = s.id_token",
        "                    pass\n                id_token = s.id_token",
        "IAM-030 sign-out checks the session's CSRF token",
    ),
    (
        "web/routes/auth.py",
        "    if not origin_ok(origin, c.settings.public_origin):\n        raise CsrfRefused()\n    id_token",
        "    id_token",
        "IAM-030 sign-out checks the Origin",
    ),
    (
        "auth/gate.py",
        "            if member.role != role.value:\n                locked",
        "            pass\n        if member.role != role.value:\n                locked",
        "IAM-051 only a re-check writes the role, so sessions do not flip it",
    ),
    (
        "auth/gate.py",
        "        if recheck_claimed:\n            await db_sessions.record_recheck(",
        "        if True:\n            await db_sessions.record_recheck(",
        "IAM-030 a GET writes nothing but the time of use",
    ),
    (
        "db/sessions.py",
        ".where(web_session.c.id == session_hash, web_session.c.roles_checked_at == seen_checked_at)",
        ".where(web_session.c.id == session_hash)",
        "IAM-021 one request at a time claims the re-check",
    ),
    (
        "web/routes/auth.py",
        'again = "/auth/login?fresh=1" if',
        "again = SIGN_IN if",
        "IAM-005 after a refusal for the code, the sign-in button asks for a fresh sign-in",
    ),
    (
        "auth/oidc.py",
        '            params["prompt"] = "login"',
        "            pass",
        "IAM-005 a fresh sign-in sends prompt=login",
    ),
    (
        "web/templates/_audit_table.html",
        "{{ r.at | clock }}",
        '{{ r.at.strftime("%H:%M") }}',
        "UX-014 the audit's hour is UTC",
    ),
    (
        "db/engine.py",
        """cursor.execute("SET TIME ZONE 'UTC'")""",
        'cursor.execute("SELECT 1")',
        "UX-014 connections in UTC",
    ),
    (
        "web/deps.py",
        '        if changes and not origin_ok(request.headers.get("origin"), c.settings.public_origin):\n'
        "            raise CsrfRefused()\n",
        "",
        "IAM-023 a change from another origin does not keep the session alive",
    ),
    (
        "db/sessions.py",
        "            web_session.c.revoked_at.is_(None),\n"
        "            web_session.c.expires_at > now,\n        )\n        .values(",
        "            web_session.c.expires_at > now,\n        )\n        .values(",
        "IAM-052 a request meeting End access is refused",
    ),
    (
        "auth/oidc.py",
        '        except json.JSONDecodeError:\n            raise SignInFailed("The token endpoint sent',
        '        except KeyError:\n            raise SignInFailed("The token endpoint sent',
        "IAM-024 a token answer that is not JSON is a failed sign-in",
    ),
    (
        "db/migrations/versions/0001_members_sessions_audit.py",
        '    for table in ("member", "audit_row"):',
        "    for table in ():",
        "OPS-016 the downgrade refuses while rows exist",
    ),
    (
        "db/sessions.py",
        "            web_session.c.expires_at > now,\n        )\n        .values(",
        "        )\n        .values(",
        "IAM-021 marking a session used refuses one past its absolute end",
    ),
    (
        "auth/rights.py",
        '    Right.LEAD: "the role test lead or administrator",',
        '    Right.LEAD: "the role test lead",',
        "IAM-044 a refusal names every role that holds the right",
    ),
]


def run(cmd: list[str], env: dict[str, str]) -> bool:
    return subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, check=False).returncode == 0  # noqa: S603


def tests_pass() -> bool:
    """Both suites, each with a bytecode cache of its own.

    Python trusts a cached module whose source has the same size and the same second of change. A
    mutation that keeps the size, restored within that second, would otherwise run stale code.
    """
    py = str(ROOT / ".venv" / "bin" / "python")
    with tempfile.TemporaryDirectory(prefix="qapro-mutation-") as cache:
        env = {**os.environ, "PYTHONPYCACHEPREFIX": cache}
        if not run([py, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"], env):
            return False
        return run([py, "-m", "pytest", "-q", "-x", "-m", "integration", "-p", "no:cacheprovider"], env)


def main() -> int:
    if not tests_pass():
        print("The tests fail before any mutation. Fix them first.")
        return 2
    caught = 0
    survivors = []
    for rel, old, new, rule in MUTATIONS:
        path = SRC / rel
        original = path.read_text()
        if original.count(old) != 1:
            print(f"SKIPPED  {rule}: the text is not found once in {rel}")
            survivors.append(f"{rule} (text not found)")
            continue
        path.write_text(original.replace(old, new))
        try:
            survived = tests_pass()
        finally:
            path.write_text(original)
        if survived:
            survivors.append(rule)
            print(f"SURVIVED {rule}")
        else:
            caught += 1
            print(f"caught   {rule}")
    print(f"\n{caught} of {len(MUTATIONS)} mutations caught.")
    for s in survivors:
        print(f"  survived: {s}")
    return 0 if not survivors else 1


if __name__ == "__main__":
    sys.exit(main())
