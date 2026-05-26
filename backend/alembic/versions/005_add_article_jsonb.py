"""add article jsonb columns for atlas/care

Revision ID: 005_add_article_jsonb
Revises: 004_tags_article_tags
Create Date: 2026-05-26

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "005_add_article_jsonb"
down_revision: Union[str, None] = "004_tags_article_tags"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "articles",
        sa.Column("phenology", JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")),
    )
    op.add_column(
        "articles",
        sa.Column("morphology", JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")),
    )
    op.add_column(
        "articles",
        sa.Column("care", JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")),
    )
    op.add_column(
        "articles",
        sa.Column("sources", JSONB(), nullable=False, server_default=sa.text("'[]'::jsonb")),
    )
    op.create_index("ix_articles_phenology", "articles", ["phenology"], unique=False, postgresql_using="gin")
    op.create_index("ix_articles_morphology", "articles", ["morphology"], unique=False, postgresql_using="gin")


def downgrade() -> None:
    op.drop_index("ix_articles_morphology", table_name="articles")
    op.drop_index("ix_articles_phenology", table_name="articles")
    op.drop_column("articles", "sources")
    op.drop_column("articles", "care")
    op.drop_column("articles", "morphology")
    op.drop_column("articles", "phenology")
