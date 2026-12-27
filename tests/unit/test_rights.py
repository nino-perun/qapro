"""The table of rights (12-identity-and-access, section 5) and IAM-040."""

from __future__ import annotations

import pytest

from qapro.auth.rights import RIGHT_LABELS, ROLE_LABELS, Right, Role, grants, role_from_realm_roles

A, L, T, V = Role.ADMINISTRATOR, Role.TEST_LEAD, Role.TESTER, Role.VIEWER

TABLE = {
    Right.MANAGE_MEMBERS: {A},
    Right.READ_AUDIT: {A},
    Right.END_ACCESS: {A, L},
    Right.LEAD: {A, L},
    Right.EXECUTE: {A, L, T},
    Right.READ_LIBRARY: {A, L, T, V},
    Right.READ_RUNS: {A, L, T, V},
    Right.READ_ALL_RUNS: {A, L, V},
    Right.EXPORT: {A, L, V},
    Right.SIGNED_IN: {A, L, T, V},
}


@pytest.mark.parametrize("right", list(Right))
def test_each_right_matches_the_table(right: Right) -> None:
    assert {r for r in Role if grants(r, right)} == TABLE[right]


@pytest.mark.parametrize(
    ("realm_roles", "expected"),
    [
        (["qa-tester", "qa-admin"], A),
        (["qa-viewer", "qa-lead"], L),
        (["qa-viewer", "qa-tester"], T),
        (["qa-viewer"], V),
        (["default-roles-qapro", "offline_access"], None),
        ([], None),
        (["qa-admins"], None),
    ],
)
def test_the_highest_role_wins(realm_roles: list[str], expected: Role | None) -> None:
    assert role_from_realm_roles(realm_roles) == expected


@pytest.mark.parametrize("right", list(Right))
def test_each_refusal_names_every_role_that_holds_the_right(right: Right) -> None:
    """The sentence of a refused page names exactly the roles of the table, no fewer (IAM-044)."""
    label = RIGHT_LABELS[right]
    if TABLE[right] == set(Role):
        assert label == "a role in the portal"
        return
    assert label.startswith("the role ")
    named = label.removeprefix("the role ").replace(" or ", ", ").split(", ")
    assert set(named) == {ROLE_LABELS[r].lower() for r in TABLE[right]}
