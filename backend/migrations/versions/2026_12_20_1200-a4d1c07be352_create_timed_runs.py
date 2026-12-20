"""Create timed_runs.

Revision ID: a4d1c07be352
Revises: f9178de53a91
Create Date: 2026-12-20 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a4d1c07be352"
down_revision: str | Sequence[str] | None = "f9178de53a91"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create the table and its indexes."""
    op.create_table(
        "timed_runs",
        sa.Column("id", sa.Integer(), sa.Identity(always=False), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("exercise_slug", sa.String(length=100), nullable=False),
        sa.Column("time_limit_seconds", sa.Integer(), nullable=False),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("outcome", sa.String(length=20), nullable=True),
        sa.CheckConstraint(
            "time_limit_seconds > 0", name=op.f("ck_timed_runs_time_limit_seconds")
        ),
        sa.CheckConstraint(
            "outcome IN ('solved', 'not_finished')",
            name=op.f("ck_timed_runs_outcome"),
        ),
        sa.CheckConstraint(
            "(finished_at IS NULL) = (outcome IS NULL)",
            name=op.f("ck_timed_runs_finished_at"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_timed_runs_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_timed_runs")),
    )
    op.create_index(
        "ix_timed_runs_user_id_exercise_slug_id",
        "timed_runs",
        ["user_id", "exercise_slug", "id"],
        unique=False,
    )
    op.create_index(
        "uq_timed_runs_user_id_open",
        "timed_runs",
        ["user_id"],
        unique=True,
        postgresql_where=sa.text("finished_at IS NULL"),
    )


def downgrade() -> None:
    """Drop the table and its indexes."""
    op.drop_index("uq_timed_runs_user_id_open", table_name="timed_runs")
    op.drop_index("ix_timed_runs_user_id_exercise_slug_id", table_name="timed_runs")
    op.drop_table("timed_runs")
