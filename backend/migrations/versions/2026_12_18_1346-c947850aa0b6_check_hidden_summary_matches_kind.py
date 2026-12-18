"""check hidden summary matches kind

Revision ID: c947850aa0b6
Revises: 96e804253a75
Create Date: 2026-12-18 13:46:16.099239

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c947850aa0b6"
down_revision: str | Sequence[str] | None = "96e804253a75"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Require a hidden summary on every submit and on nothing else."""
    op.create_check_constraint(
        constraint_name=op.f("ck_attempts_hidden_summary"),
        table_name="attempts",
        condition="(kind = 'submit') = (hidden_summary IS NOT NULL)",
    )


def downgrade() -> None:
    """Drop the hidden summary check."""
    op.drop_constraint(
        constraint_name=op.f("ck_attempts_hidden_summary"),
        table_name="attempts",
        type_="check",
    )
