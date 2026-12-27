"""DM-007 and ARC-013: each value set of the code equals its CHECK constraint, in the models and in
the migration as shipped. QA-010 point 5."""

from __future__ import annotations

import re
from pathlib import Path

from sqlalchemy import CheckConstraint

from qapro.auth.rights import ROLES
from qapro.db import tables
from qapro.db.migrate import MIGRATIONS

MIGRATION_TEXT = "\n".join(p.read_text() for p in sorted((MIGRATIONS / "versions").glob("*.py")))


def _check(table: str, name: str) -> str:
    for c in tables.metadata.tables[f"qapro.{table}"].constraints:
        if isinstance(c, CheckConstraint) and c.name == f"ck_{table}_{name}":
            return str(c.sqltext)
    raise AssertionError(f"no CHECK {name} on {table}")


def _values(sql: str) -> set[str]:
    return set(re.findall(r"'([a-z_]+)'", sql))


def _migration_check(name: str) -> str:
    m = re.search(
        rf"CONSTRAINT ck_{name}\s+CHECK \((.*?)\)\s*[,)]\s*$", MIGRATION_TEXT, re.MULTILINE | re.DOTALL
    )
    assert m, f"ck_{name} not in the migrations"
    return m.group(1)


def test_member_roles_equal_the_roles_of_the_portal() -> None:
    assert set(tables.MEMBER_ROLES) == set(ROLES)
    assert _values(_check("member", "role")) == set(ROLES)
    assert _values(_migration_check("member_role")) == set(ROLES)
    assert _values(_check("audit_row", "actor_role")) == set(ROLES)
    assert _values(_migration_check("audit_row_actor_role")) == set(ROLES)


def test_member_states() -> None:
    assert _values(_check("member", "state")) == set(tables.MEMBER_STATES) == {"active", "ended"}
    assert _values(_migration_check("member_state")) == set(tables.MEMBER_STATES)


def test_every_table_names_its_grant_set() -> None:
    for table in tables.metadata.tables.values():
        assert table.info.get("grants") in (tables.WRITTEN_ONCE, tables.CHANGED_IN_PLACE), table.name


def test_migrations_never_grant_delete() -> None:
    grants = re.findall(r"\bGRANT\s+[A-Z ,()_a-z]*?\s+ON\b", MIGRATION_TEXT)
    assert grants, "the migrations grant nothing"
    assert not [g for g in grants if "DELETE" in g.upper()], grants
    assert Path(MIGRATIONS / "env.py").exists()
