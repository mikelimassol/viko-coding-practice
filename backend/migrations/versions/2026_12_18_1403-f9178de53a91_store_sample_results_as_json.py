"""store sample results as json

Revision ID: f9178de53a91
Revises: c947850aa0b6
Create Date: 2026-12-18 14:03:17.983360

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "f9178de53a91"
down_revision: str | Sequence[str] | None = "c947850aa0b6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Keep the sample results as written: jsonb re-sorts object keys."""
    op.alter_column(
        table_name="attempts",
        column_name="sample_results",
        existing_type=postgresql.JSONB(),
        type_=sa.JSON(),
        existing_nullable=False,
        postgresql_using="sample_results::json",
    )


def downgrade() -> None:
    """Return the sample results to jsonb."""
    op.alter_column(
        table_name="attempts",
        column_name="sample_results",
        existing_type=sa.JSON(),
        type_=postgresql.JSONB(),
        existing_nullable=False,
        postgresql_using="sample_results::jsonb",
    )
