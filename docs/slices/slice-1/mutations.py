"""Mutation check of slice 1 (QA-020, QA-021).

Each mutation undoes one rule in the code. The script applies it, runs the unit and integration
tests, confirms that at least one test fails, and restores the file. Run from the repository root
with the test database up (tools/test-db.sh):

    set -a; . ./.test-db.env; set +a
    .venv/bin/python docs/slices/slice-1/mutations.py
"""

from __future__ import annotations

import subprocess
import sys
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
    ("db/sessions.py", "        web_session.c.expires_at > now,\n", "", "IAM-021 absolute end in the query"),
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
        "        if member.role != role.value:\n            locked",
        "        if False:\n            locked",
        "IAM-043 member row follows the token",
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
        '    if origin.rstrip("/") != public_origin.rstrip("/"):\n        return False\n',
        "",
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
]


def run(cmd: list[str]) -> bool:
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, check=False).returncode == 0  # noqa: S603


def tests_pass() -> bool:
    py = str(ROOT / ".venv" / "bin" / "python")
    unit = run([py, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"])
    if not unit:
        return False
    return run([py, "-m", "pytest", "-q", "-x", "-m", "integration", "-p", "no:cacheprovider"])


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
