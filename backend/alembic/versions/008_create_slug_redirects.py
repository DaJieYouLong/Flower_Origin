"""create article_slug_redirects

Revision ID: 008_create_slug_redirects
Revises: 007_create_article_aliases
Create Date: 2026-05-26

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "008_create_slug_redirects"
down_revision: Union[str, None] = "007_create_article_aliases"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "article_slug_redirects",
        sa.Column("old_slug", sa.String(length=200), nullable=False),
        sa.Column("article_id", sa.UUID(), nullable=False),
        sa.Column("new_slug", sa.String(length=200), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["article_id"], ["articles.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("old_slug"),
    )
    op.create_index(
        "ix_slug_redirects_article_id",
        "article_slug_redirects",
        ["article_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_slug_redirects_article_id", table_name="article_slug_redirects")
    op.drop_table("article_slug_redirects")
