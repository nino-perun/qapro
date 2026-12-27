"""The tables of the portal, as SQLAlchemy Core (section 3 of 05-data-model).

The db layer imports no other layer of the portal but config. Value sets are written here as
literals for their CHECK constraints; tests compare them with the constants of the layer that
decides on them (DM-007, ARC-013).
"""

from __future__ import annotations

from typing import Final

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Column,
    ForeignKey,
    Identity,
    Index,
    MetaData,
    Table,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, INET, JSONB, TIMESTAMP

SCHEMA: Final = "qapro"
OWNER_ROLE: Final = "qapro_owner"
APP_ROLE: Final = "qapro_app"

# DM-008: one naming convention for every constraint.
NAMING: Final = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

metadata = MetaData(schema=SCHEMA, naming_convention=NAMING)

MEMBER_ROLES: Final = ("administrator", "test_lead", "tester", "viewer")
MEMBER_STATES: Final = ("active", "ended")

# The grant set of each table (DM-003).
WRITTEN_ONCE: Final = "written_once"
CHANGED_IN_PLACE: Final = "changed_in_place"


def _ts(name: str, *, nullable: bool, default_now: bool = False) -> Column[object]:
    return Column(
        name,
        TIMESTAMP(timezone=True),
        nullable=nullable,
        server_default=text("now()") if default_now else None,
    )


def _in(column: str, values: tuple[str, ...]) -> str:
    return f"{column} IN ({', '.join(repr(v) for v in values)})"


member = Table(
    "member",
    metadata,
    Column("id", BigInteger, Identity(always=True), primary_key=True),
    Column("idp_subject", Text, nullable=False, unique=True),
    Column("user_name", Text, nullable=False),
    Column("full_name", Text, nullable=True),
    Column("email", Text, nullable=True),
    Column("role", Text, nullable=False),
    Column("state", Text, nullable=False, server_default=text("'active'")),
    _ts("first_sign_in_at", nullable=False),
    _ts("last_sign_in_at", nullable=False),
    _ts("ended_at", nullable=True),
    Column("ended_by_member_id", BigInteger, ForeignKey(f"{SCHEMA}.member.id"), nullable=True),
    CheckConstraint(_in("role", MEMBER_ROLES), name="role"),
    CheckConstraint(_in("state", MEMBER_STATES), name="state"),
    CheckConstraint("(state = 'ended') = (ended_at IS NOT NULL)", name="ended_at"),
    info={"grants": CHANGED_IN_PLACE},
)

web_session = Table(
    "web_session",
    metadata,
    Column("id", Text, primary_key=True),
    Column("member_id", BigInteger, ForeignKey(f"{SCHEMA}.member.id"), nullable=False),
    Column("idp_subject", Text, nullable=False),
    Column("user_name", Text, nullable=False),
    Column("roles", ARRAY(Text), nullable=False),
    Column("groups", ARRAY(Text), nullable=False),
    Column("csrf_token", Text, nullable=False),
    Column("id_token", Text, nullable=True),
    Column("refresh_token", Text, nullable=True),
    _ts("created_at", nullable=False),
    _ts("last_seen_at", nullable=False),
    _ts("roles_checked_at", nullable=False),
    _ts("expires_at", nullable=False),
    _ts("revoked_at", nullable=True),
    Column("user_agent", Text, nullable=True),
    Column("source_ip", INET, nullable=True),
    CheckConstraint("char_length(id) = 64", name="id_is_sha256"),
    Index(None, "member_id"),
    Index(None, "expires_at"),
    info={"grants": CHANGED_IN_PLACE},
)

audit_row = Table(
    "audit_row",
    metadata,
    Column("id", BigInteger, Identity(always=True), primary_key=True),
    _ts("at", nullable=False, default_now=True),
    Column("actor_member_id", BigInteger, ForeignKey(f"{SCHEMA}.member.id"), nullable=True),
    Column("actor_name", Text, nullable=False),
    Column("actor_role", Text, nullable=True),
    Column("action", Text, nullable=False),
    Column("subject_member_id", BigInteger, ForeignKey(f"{SCHEMA}.member.id"), nullable=True),
    Column("detail", JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    Column("source_ip", INET, nullable=True),
    CheckConstraint(_in("actor_role", MEMBER_ROLES), name="actor_role"),
    Index(None, "at"),
    Index(None, "actor_member_id"),
    info={"grants": WRITTEN_ONCE},
)
