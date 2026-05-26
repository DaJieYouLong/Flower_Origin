"""create article_aliases

Revision ID: 007_create_article_aliases
Revises: 006_favorites_notes
Create Date: 2026-05-26

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "007_create_article_aliases"
down_revision: Union[str, None] = "006_favorites_notes"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "article_aliases",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("article_id", sa.UUID(), nullable=False),
        sa.Column("alias", sa.String(length=200), nullable=False),
        sa.Column("sort_order", sa.Integer(), server_default="0", nullable=False),
        sa.ForeignKeyConstraint(["article_id"], ["articles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("article_id", "alias", name="uq_article_aliases_article_alias"),
    )
    op.create_index("ix_article_aliases_alias", "article_aliases", ["alias"], unique=False)
    op.create_index("ix_article_aliases_article_id", "article_aliases", ["article_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_article_aliases_article_id", table_name="article_aliases")
    op.drop_index("ix_article_aliases_alias", table_name="article_aliases")
    op.drop_table("article_aliases")
