"""The top bar (UX-030, UX-031, IAM-045). It shows a member only the pages their role opens; the gate
still refuses. Pages of later slices join the list when they are built (decision 27)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from qapro.auth.rights import Right, Role, grants


@dataclass(frozen=True, slots=True)
class NavItem:
    key: str
    label: str
    path: str
    right: Right


NAV: Final = (
    NavItem("my_work", "My work", "/my-work", Right.EXECUTE),
    NavItem("members", "Members and audit", "/members", Right.END_ACCESS),
    NavItem("guide", "How it works", "/guide", Right.SIGNED_IN),
)


def items_for(role: Role) -> list[NavItem]:
    return [item for item in NAV if grants(role, item.right)]


def home_for(role: Role) -> str:
    """Where a member lands after sign-in: My work, or How it works for a viewer until Readiness exists."""
    return "/my-work" if grants(role, Right.EXECUTE) else "/guide"
