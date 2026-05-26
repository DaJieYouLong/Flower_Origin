"""extend articles with browse list columns

Revision ID: 003_extend_articles_browse_columns
Revises: 002_create_users_and_user_tokens
Create Date: 2026-05-26

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "003_article_browse_cols"
down_revision: Union[str, None] = "002_create_users_and_user_tokens"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("articles", sa.Column("summary_zh", sa.String(length=1000), nullable=True))
    op.add_column("articles", sa.Column("family_zh", sa.String(length=200), nullable=True))
    op.add_column("articles", sa.Column("genus_zh", sa.String(length=200), nullable=True))
    op.create_index("ix_articles_family_genus", "articles", ["family_zh", "genus_zh"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_articles_family_genus", table_name="articles")
    op.drop_column("articles", "genus_zh")
    op.drop_column("articles", "family_zh")
    op.drop_column("articles", "summary_zh")
