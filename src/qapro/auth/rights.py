"""Roles and rights (IAM-010, IAM-040, section 5 of 12-identity-and-access).

The value set of the roles lives here, in the auth layer, because the auth layer decides on it and may
not import the domain. The CHECK constraint of ``member.role`` is compared with ``ROLES`` by a test.

TQPro has no internal and external members, so no role is capped (spec-changes, section 2).
"""

from __future__ import annotations

from collections.abc import Iterable
from enum import StrEnum
from typing import Final


class Role(StrEnum):
    ADMINISTRATOR = "administrator"
    TEST_LEAD = "test_lead"
    TESTER = "tester"
    VIEWER = "viewer"


ROLES: Final = tuple(r.value for r in Role)

ROLE_LABELS: Final[dict[Role, str]] = {
    Role.ADMINISTRATOR: "Administrator",
    Role.TEST_LEAD: "Test lead",
    Role.TESTER: "Tester",
    Role.VIEWER: "Viewer",
}

# Highest first (IAM-040).
_ORDER: Final = (Role.ADMINISTRATOR, Role.TEST_LEAD, Role.TESTER, Role.VIEWER)

# The realm roles that give each role of the portal (IAM-010, target profile section 6).
REALM_ROLES: Final[dict[str, Role]] = {
    "qa-admin": Role.ADMINISTRATOR,
    "qa-lead": Role.TEST_LEAD,
    "qa-tester": Role.TESTER,
    "qa-viewer": Role.VIEWER,
}

# The groups that hold those realm roles. Used only in sentences that tell a member what to ask for.
GROUPS: Final[dict[Role, str]] = {
    Role.ADMINISTRATOR: "qa-admins",
    Role.TEST_LEAD: "qa-leads",
    Role.TESTER: "qa-testers",
    Role.VIEWER: "qa-viewers",
}


def role_from_realm_roles(realm_roles: Iterable[str]) -> Role | None:
    """The highest role of the portal among the realm roles of a token, or None (IAM-040)."""
    held = {REALM_ROLES[r] for r in realm_roles if r in REALM_ROLES}
    for role in _ORDER:
        if role in held:
            return role
    return None


class Right(StrEnum):
    SIGNED_IN = "signed_in"
    MANAGE_MEMBERS = "manage_members"
    READ_AUDIT = "read_audit"
    END_ACCESS = "end_access"
    LEAD = "lead"
    EXECUTE = "execute"
    READ_LIBRARY = "read_library"
    READ_RUNS = "read_runs"
    READ_ALL_RUNS = "read_all_runs"
    EXPORT = "export"


# The table of section 5. READ_RUNS is held by every role; a tester reads only their own runs,
# which the queries of slice 3 enforce.
_GRANTS: Final[dict[Right, frozenset[Role]]] = {
    Right.SIGNED_IN: frozenset(Role),
    Right.MANAGE_MEMBERS: frozenset({Role.ADMINISTRATOR}),
    Right.READ_AUDIT: frozenset({Role.ADMINISTRATOR}),
    Right.END_ACCESS: frozenset({Role.ADMINISTRATOR, Role.TEST_LEAD}),
    Right.LEAD: frozenset({Role.ADMINISTRATOR, Role.TEST_LEAD}),
    Right.EXECUTE: frozenset({Role.ADMINISTRATOR, Role.TEST_LEAD, Role.TESTER}),
    Right.READ_LIBRARY: frozenset(Role),
    Right.READ_RUNS: frozenset(Role),
    Right.READ_ALL_RUNS: frozenset({Role.ADMINISTRATOR, Role.TEST_LEAD, Role.VIEWER}),
    Right.EXPORT: frozenset({Role.ADMINISTRATOR, Role.TEST_LEAD, Role.VIEWER}),
}

RIGHT_LABELS: Final[dict[Right, str]] = {
    Right.SIGNED_IN: "a role in the portal",
    Right.MANAGE_MEMBERS: "the role administrator",
    Right.READ_AUDIT: "the role administrator",
    Right.END_ACCESS: "the role test lead or administrator",
    Right.LEAD: "the role test lead or administrator",
    Right.EXECUTE: "the role tester, test lead or administrator",
    Right.READ_LIBRARY: "a role in the portal",
    Right.READ_RUNS: "a role in the portal",
    Right.READ_ALL_RUNS: "the role viewer, test lead or administrator",
    Right.EXPORT: "the role viewer, test lead or administrator",
}


def grants(role: Role, right: Right) -> bool:
    return role in _GRANTS[right]
