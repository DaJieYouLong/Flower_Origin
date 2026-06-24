"""contributions submitter_id nullable for account deletion

Revision ID: 015_submitter_nullable
Revises: 014_search_document_pg_trgm
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "015_submitter_nullable"
down_revision: Union[str, None] = "014_search_document_pg_trgm"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint("contributions_submitter_id_fkey", "contributions", type_="foreignkey")
    op.alter_column("contributions", "submitter_id", existing_type=sa.UUID(), nullable=True)
    op.create_foreign_key(
        "contributions_submitter_id_fkey",
        "contributions",
        "users",
        ["submitter_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint("contributions_submitter_id_fkey", "contributions", type_="foreignkey")
    op.alter_column("contributions", "submitter_id", existing_type=sa.UUID(), nullable=False)
    op.create_foreign_key(
        "contributions_submitter_id_fkey",
        "contributions",
        "users",
        ["submitter_id"],
        ["id"],
        ondelete="RESTRICT",
    )
