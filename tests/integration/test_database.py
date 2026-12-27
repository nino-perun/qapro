"""The migrations, the grants, the models and the session query against a real database.

QA-010 point 2, QA-011, DM-003 to DM-005, DM-010, IAM-021, ARC-022.
"""

from __future__ import annotations

from datetime import timedelta

import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import DBAPIError, ProgrammingError
from sqlalchemy.ext.asyncio import AsyncEngine

from qapro.db import members, migrate, sessions, tables
from qapro.db.engine import SchemaNotReady, build_engine, check_schema
from qapro.db.urls import sqlalchemy_url
from tests.integration.conftest import FakeClock

pytestmark = pytest.mark.integration


def test_a_downgrade_refuses_while_members_or_audit_rows_exist(
    owner_url: str, owner_engine: Engine, clean: None
) -> None:
    """OPS-016: a downgrade that would lose data refuses, with a sentence."""
    head = migrate.head_revision()
    with owner_engine.begin() as conn:
        conn.execute(text("INSERT INTO qapro.audit_row (action, actor_name) VALUES ('signed_out', 'Lina')"))
    with pytest.raises(RuntimeError, match="the table audit_row holds rows"):
        migrate.downgrade(owner_url, "base")
    assert migrate.current(owner_url) == head
    with owner_engine.connect() as conn:
        assert conn.execute(text("SELECT count(*) FROM qapro.audit_row")).scalar() == 1


async def test_every_connection_works_in_utc(app_url: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """A time read back is UTC even when the server or the client defaults to another zone (UX-014)."""
    monkeypatch.setenv("PGTZ", "Asia/Dubai")
    e = build_engine(app_url)
    try:
        async with e.connect() as conn:
            assert (await conn.execute(text("SHOW timezone"))).scalar() == "UTC"
    finally:
        await e.dispose()


def test_migrations_go_down_and_up_again(owner_url: str, owner_engine: Engine, clean: None) -> None:
    head = migrate.head_revision()
    assert migrate.current(owner_url) == head
    migrate.downgrade(owner_url, "base")
    assert migrate.current(owner_url) is None
    with owner_engine.connect() as conn:
        assert conn.execute(text("SELECT to_regclass('qapro.member')")).scalar() is None
    migrate.upgrade(owner_url)
    assert migrate.current(owner_url) == head


def test_models_match_the_migrations_column_by_column(owner_engine: Engine) -> None:
    found = inspect(owner_engine)
    for table in tables.metadata.tables.values():
        db_columns = {c["name"]: c for c in found.get_columns(table.name, schema=tables.SCHEMA)}
        assert set(db_columns) == {c.name for c in table.columns}, table.name
        for column in table.columns:
            db = db_columns[column.name]
            assert db["nullable"] == column.nullable, f"{table.name}.{column.name} nullable"
            in_db = db["type"].compile(dialect=owner_engine.dialect)
            in_code = column.type.compile(dialect=owner_engine.dialect)
            assert in_db == in_code, f"{table.name}.{column.name}: {in_db} against {in_code}"
        db_checks = {c["name"] for c in found.get_check_constraints(table.name, schema=tables.SCHEMA)}
        code_checks = {c.name for c in table.constraints if c.__class__.__name__ == "CheckConstraint"}
        assert db_checks == code_checks, table.name
        db_indexes = {
            i["name"]
            for i in found.get_indexes(table.name, schema=tables.SCHEMA)
            if not i.get("duplicates_constraint")
        }
        assert db_indexes == {i.name for i in table.indexes}, table.name
        db_uniques = {u["name"] for u in found.get_unique_constraints(table.name, schema=tables.SCHEMA)}
        code_uniques = {c.name for c in table.constraints if c.__class__.__name__ == "UniqueConstraint"}
        assert db_uniques == code_uniques, table.name
        db_fks = {f["name"] for f in found.get_foreign_keys(table.name, schema=tables.SCHEMA)}
        assert db_fks == {f.name for f in table.foreign_key_constraints}, table.name


def test_check_constraints_hold_the_value_sets(owner_engine: Engine) -> None:
    with owner_engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint "
                "WHERE connamespace = 'qapro'::regnamespace AND contype = 'c'"
            )
        ).all()
    defs: dict[str, str] = {str(name): str(body) for name, body in rows}
    for role in tables.MEMBER_ROLES:
        assert f"'{role}'" in defs["ck_member_role"]
        assert f"'{role}'" in defs["ck_audit_row_actor_role"]
    for state in tables.MEMBER_STATES:
        assert f"'{state}'" in defs["ck_member_state"]


@pytest.fixture
def app_sync(app_url: str, clean: None) -> Engine:
    return create_engine(sqlalchemy_url(app_url))


def _insert_member(conn: object) -> None:
    conn.execute(  # type: ignore[attr-defined]
        text(
            "INSERT INTO qapro.member (idp_subject, user_name, role, first_sign_in_at, last_sign_in_at) "
            "VALUES ('s1', 'u1', 'tester', now(), now())"
        )
    )


@pytest.mark.parametrize("table", ["member", "web_session", "audit_row", "alembic_version"])
def test_the_application_role_cannot_delete(app_sync: Engine, table: str) -> None:
    with pytest.raises(ProgrammingError, match="permission denied"), app_sync.begin() as conn:
        conn.execute(text(f"DELETE FROM qapro.{table}"))  # noqa: S608 - a constant


def test_the_application_role_cannot_change_the_audit(app_sync: Engine) -> None:
    with app_sync.begin() as conn:
        _insert_member(conn)
        conn.execute(
            text("INSERT INTO qapro.audit_row (actor_name, action) VALUES ('The portal', 'signed_in')")
        )
    with pytest.raises(ProgrammingError, match="permission denied"), app_sync.begin() as conn:
        conn.execute(text("UPDATE qapro.audit_row SET action = 'signed_out'"))
    with pytest.raises(ProgrammingError, match="permission denied"), app_sync.begin() as conn:
        conn.execute(text("TRUNCATE qapro.audit_row"))


def test_the_application_role_reads_the_revision_and_owns_nothing(app_sync: Engine) -> None:
    with app_sync.begin() as conn:
        assert conn.execute(text("SELECT version_num FROM qapro.alembic_version")).scalar()
        owned = conn.execute(
            text("SELECT count(*) FROM pg_tables WHERE schemaname = 'qapro' AND tableowner = current_user")
        ).scalar()
        assert owned == 0
    with pytest.raises(ProgrammingError, match="permission denied"), app_sync.begin() as conn:
        conn.execute(text("UPDATE qapro.alembic_version SET version_num = 'x'"))
    with pytest.raises(ProgrammingError, match="permission denied"), app_sync.begin() as conn:
        conn.execute(text("CREATE TABLE qapro.extra (id int)"))


def test_member_constraints_refuse_bad_values(app_sync: Engine) -> None:
    with pytest.raises(DBAPIError, match="ck_member_role"), app_sync.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO qapro.member (idp_subject, user_name, role, first_sign_in_at, last_sign_in_at) "
                "VALUES ('s', 'u', 'owner', now(), now())"
            )
        )
    with app_sync.begin() as conn:
        _insert_member(conn)
    with pytest.raises(DBAPIError, match="ck_member_ended_at"), app_sync.begin() as conn:
        conn.execute(text("UPDATE qapro.member SET state = 'ended'"))


async def test_the_start_up_check_compares_the_revision(engine: AsyncEngine) -> None:
    await check_schema(engine, migrate.head_revision())
    with pytest.raises(SchemaNotReady, match="Run the migrations first"):
        await check_schema(engine, "9999")


async def test_expiry_is_part_of_the_session_query(engine: AsyncEngine) -> None:
    clock = FakeClock()
    now = clock()
    async with engine.begin() as conn:
        m = await members.insert(
            conn, subject="s", user_name="u", full_name=None, email=None, role="tester", now=now
        )
        for h, created, expires in [
            ("a" * 64, now, now + timedelta(hours=8)),
            ("b" * 64, now - timedelta(minutes=21), now + timedelta(hours=7)),
            ("c" * 64, now - timedelta(hours=9), now - timedelta(hours=1)),
            ("d" * 64, now, now + timedelta(hours=8)),
            # Used a minute ago, so only the absolute end can refuse it.
            ("f" * 64, now - timedelta(minutes=1), now - timedelta(seconds=1)),
        ]:
            await sessions.insert(
                conn,
                session_hash=h,
                member_id=m.id,
                subject="s",
                user_name="u",
                roles=["qa-tester"],
                groups=[],
                csrf_token="c",
                id_token=None,
                refresh_token=None,
                now=created,
                expires_at=expires,
                user_agent=None,
                source_ip="127.0.0.1",
            )
        await sessions.revoke(conn, "d" * 64, now=now)
    async with engine.connect() as conn:
        idle = timedelta(minutes=20)
        assert await sessions.live(conn, "a" * 64, now=now, idle=idle) is not None
        assert await sessions.live(conn, "b" * 64, now=now, idle=idle) is None  # idle
        assert await sessions.live(conn, "c" * 64, now=now, idle=idle) is None  # past the absolute end
        assert await sessions.live(conn, "d" * 64, now=now, idle=idle) is None  # revoked
        assert await sessions.live(conn, "e" * 64, now=now, idle=idle) is None  # unknown
        assert await sessions.live(conn, "f" * 64, now=now, idle=idle) is None  # past the end, not idle
    async with engine.begin() as conn:
        # Marking a session used also refuses one that ended meanwhile (IAM-052, IAM-021).
        assert await sessions.touch(conn, "a" * 64, now=now) is True
        assert await sessions.touch(conn, "d" * 64, now=now) is False  # revoked
        assert await sessions.touch(conn, "f" * 64, now=now) is False  # past the absolute end
