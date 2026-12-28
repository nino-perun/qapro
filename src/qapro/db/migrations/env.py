"""Alembic environment of the portal. Run through ``qapro.db.migrate``, never the alembic CLI."""

from __future__ import annotations

from alembic import context
from sqlalchemy import Connection, text

from qapro.db.tables import SCHEMA, metadata

config = context.config


def _run(connection: Connection) -> None:
    # The version table lives in the portal's schema (DM-001), so the schema must exist first.
    connection.execute(text(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}"))
    connection.commit()
    context.configure(
        connection=connection,
        target_metadata=metadata,
        version_table_schema=SCHEMA,
        transaction_per_migration=True,
    )
    with context.begin_transaction():
        context.run_migrations()


connection = config.attributes.get("connection")
if connection is None:
    raise RuntimeError("Run the migrations through qapro.db.migrate.")
_run(connection)
