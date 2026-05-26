"""create contributions

Revision ID: 011_create_contributions
Revises: 010_create_article_images
Create Date: 2026-05-26

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "011_create_contributions"
down_revision: Union[str, None] = "010_create_article_images"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "contributions",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("article_id", sa.UUID(), nullable=False),
        sa.Column("submitter_id", sa.UUID(), nullable=False),
        sa.Column("payload", JSONB, nullable=False),
        sa.Column(
            "state",
            sa.String(length=32),
            server_default="pending_review",
            nullable=False,
        ),
        sa.Column("reviewer_id", sa.UUID(), nullable=True),
        sa.Column("review_note", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["article_id"], ["articles.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["submitter_id"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["reviewer_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint(
            "state IN ('pending_review', 'approved', 'rejected')",
            name="ck_contributions_state",
        ),
    )
    op.create_index(
        "ix_contributions_queue",
        "contributions",
        ["state", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_contributions_submitter",
        "contributions",
        ["submitter_id", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_contributions_submitter", table_name="contributions")
    op.drop_index("ix_contributions_queue", table_name="contributions")
    op.drop_table("contributions")
