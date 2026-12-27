"""Run the migrations as the owner role (DM-002, OPS-013).

Usage, on a box whose environment holds the settings::

    python -m qapro.db.migrate upgrade
    python -m qapro.db.migrate downgrade <revision>
    python -m qapro.db.migrate current
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, text

from qapro.config.settings import SettingsError, load_settings
from qapro.db.tables import SCHEMA
from qapro.db.urls import sqlalchemy_url

MIGRATIONS = Path(__file__).parent / "migrations"
# A fixed number for the lock that keeps two migrations apart (OPS-013).
MIGRATION_LOCK = 7_310_001


def _config() -> Config:
    cfg = Config()
    cfg.set_main_option("script_location", str(MIGRATIONS))
    return cfg


def head_revision() -> str:
    head = ScriptDirectory.from_config(_config()).get_current_head()
    if head is None:
        raise RuntimeError("The migrations have no head.")
    return head


def _run(url: str, action: str, revision: str) -> None:
    engine = create_engine(sqlalchemy_url(url))
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT pg_advisory_lock(:k)"), {"k": MIGRATION_LOCK})
            conn.commit()
            try:
                cfg = _config()
                cfg.attributes["connection"] = conn
                if action == "upgrade":
                    command.upgrade(cfg, revision)
                else:
                    command.downgrade(cfg, revision)
            finally:
                conn.execute(text("SELECT pg_advisory_unlock(:k)"), {"k": MIGRATION_LOCK})
                conn.commit()
    finally:
        engine.dispose()


def upgrade(url: str, revision: str = "head") -> None:
    _run(url, "upgrade", revision)


def downgrade(url: str, revision: str) -> None:
    _run(url, "downgrade", revision)


def current(url: str) -> str | None:
    engine = create_engine(sqlalchemy_url(url))
    try:
        with engine.connect() as conn:
            exists = conn.execute(text("SELECT to_regclass(:t)"), {"t": f"{SCHEMA}.alembic_version"}).scalar()
            if exists is None:
                return None
            return conn.execute(text(f"SELECT version_num FROM {SCHEMA}.alembic_version")).scalar()  # noqa: S608
    finally:
        engine.dispose()


def main(argv: list[str]) -> int:
    try:
        settings = load_settings(os.environ)
    except SettingsError as exc:
        print(exc, file=sys.stderr)
        return 2
    if settings.migrate_database_url is None:
        print("QAPRO_MIGRATE_DATABASE_URL is missing.", file=sys.stderr)
        return 2
    url = settings.migrate_database_url.reveal()
    match argv:
        case ["upgrade"]:
            upgrade(url)
        case ["downgrade", revision]:
            try:
                downgrade(url, revision)
            except RuntimeError as exc:  # a downgrade that refuses says why (OPS-016)
                print(exc, file=sys.stderr)
                return 1
        case ["current"]:
            print(current(url) or "none")
        case _:
            print(__doc__, file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
