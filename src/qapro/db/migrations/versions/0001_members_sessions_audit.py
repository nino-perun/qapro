"""Members, sessions and the audit, with the two roles' grants (slice 1).

Revision ID: 0001
Revises:
Create Date: 2026-12-27
"""

from __future__ import annotations

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

# Frozen as shipped: a later change is a new revision, never an edit of this one.
SCHEMA = "qapro"
APP = "qapro_app"


def upgrade() -> None:
    op.execute(f"""
        CREATE TABLE {SCHEMA}.member (
            id bigint GENERATED ALWAYS AS IDENTITY,
            idp_subject text NOT NULL,
            user_name text NOT NULL,
            full_name text,
            email text,
            role text NOT NULL,
            state text NOT NULL DEFAULT 'active',
            first_sign_in_at timestamptz NOT NULL,
            last_sign_in_at timestamptz NOT NULL,
            ended_at timestamptz,
            ended_by_member_id bigint,
            CONSTRAINT pk_member PRIMARY KEY (id),
            CONSTRAINT uq_member_idp_subject UNIQUE (idp_subject),
            CONSTRAINT fk_member_ended_by_member_id_member
                FOREIGN KEY (ended_by_member_id) REFERENCES {SCHEMA}.member (id),
            CONSTRAINT ck_member_role
                CHECK (role IN ('administrator', 'test_lead', 'tester', 'viewer')),
            CONSTRAINT ck_member_state CHECK (state IN ('active', 'ended')),
            CONSTRAINT ck_member_ended_at CHECK ((state = 'ended') = (ended_at IS NOT NULL))
        )
    """)
    op.execute(f"""
        CREATE TABLE {SCHEMA}.web_session (
            id text NOT NULL,
            member_id bigint NOT NULL,
            idp_subject text NOT NULL,
            user_name text NOT NULL,
            roles text[] NOT NULL,
            groups text[] NOT NULL,
            csrf_token text NOT NULL,
            id_token text,
            refresh_token text,
            created_at timestamptz NOT NULL,
            last_seen_at timestamptz NOT NULL,
            roles_checked_at timestamptz NOT NULL,
            expires_at timestamptz NOT NULL,
            revoked_at timestamptz,
            user_agent text,
            source_ip inet,
            CONSTRAINT pk_web_session PRIMARY KEY (id),
            CONSTRAINT fk_web_session_member_id_member
                FOREIGN KEY (member_id) REFERENCES {SCHEMA}.member (id),
            CONSTRAINT ck_web_session_id_is_sha256 CHECK (char_length(id) = 64)
        )
    """)
    op.execute(f"CREATE INDEX ix_web_session_member_id ON {SCHEMA}.web_session (member_id)")
    op.execute(f"CREATE INDEX ix_web_session_expires_at ON {SCHEMA}.web_session (expires_at)")
    op.execute(f"""
        CREATE TABLE {SCHEMA}.audit_row (
            id bigint GENERATED ALWAYS AS IDENTITY,
            at timestamptz NOT NULL DEFAULT now(),
            actor_member_id bigint,
            actor_name text NOT NULL,
            actor_role text,
            action text NOT NULL,
            subject_member_id bigint,
            detail jsonb NOT NULL DEFAULT '{{}}'::jsonb,
            source_ip inet,
            CONSTRAINT pk_audit_row PRIMARY KEY (id),
            CONSTRAINT fk_audit_row_actor_member_id_member
                FOREIGN KEY (actor_member_id) REFERENCES {SCHEMA}.member (id),
            CONSTRAINT fk_audit_row_subject_member_id_member
                FOREIGN KEY (subject_member_id) REFERENCES {SCHEMA}.member (id),
            CONSTRAINT ck_audit_row_actor_role
                CHECK (actor_role IN ('administrator', 'test_lead', 'tester', 'viewer'))
        )
    """)
    op.execute(f"CREATE INDEX ix_audit_row_at ON {SCHEMA}.audit_row (at)")
    op.execute(f"CREATE INDEX ix_audit_row_actor_member_id ON {SCHEMA}.audit_row (actor_member_id)")

    # DM-001 to DM-003: the application role holds exactly one grant set per table, never DELETE.
    op.execute(f"GRANT USAGE ON SCHEMA {SCHEMA} TO {APP}")
    op.execute(f"REVOKE ALL ON TABLE {SCHEMA}.alembic_version FROM {APP}")
    op.execute(f"GRANT SELECT ON TABLE {SCHEMA}.alembic_version TO {APP}")
    for table in ("member", "web_session"):  # changed in place
        op.execute(f"REVOKE ALL ON TABLE {SCHEMA}.{table} FROM {APP}")
        op.execute(f"GRANT SELECT, INSERT, UPDATE ON TABLE {SCHEMA}.{table} TO {APP}")
    op.execute(f"REVOKE ALL ON TABLE {SCHEMA}.audit_row FROM {APP}")  # written once
    op.execute(f"GRANT SELECT, INSERT ON TABLE {SCHEMA}.audit_row TO {APP}")


def downgrade() -> None:
    # OPS-016: a downgrade that would lose data refuses while a table holds rows. Sessions are not
    # data worth keeping; the members and the audit are.
    bind = op.get_bind()
    for table in ("member", "audit_row"):
        if bind.exec_driver_sql(f"SELECT EXISTS (SELECT 1 FROM {SCHEMA}.{table})").scalar():  # noqa: S608 - constants
            raise RuntimeError(
                f"The downgrade of revision 0001 refuses: the table {table} holds rows, "
                "and the downgrade would delete them."
            )
    op.execute(f"DROP TABLE {SCHEMA}.audit_row")
    op.execute(f"DROP TABLE {SCHEMA}.web_session")
    op.execute(f"DROP TABLE {SCHEMA}.member")
    op.execute(f"REVOKE ALL ON TABLE {SCHEMA}.alembic_version FROM {APP}")
    op.execute(f"REVOKE USAGE ON SCHEMA {SCHEMA} FROM {APP}")
