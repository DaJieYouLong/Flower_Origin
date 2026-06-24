"""add class_zh and order_zh for browse taxonomy

Revision ID: 017_taxonomy_class_order
Revises: 016_create_home_featured_slots
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "017_taxonomy_class_order"
down_revision: Union[str, None] = "016_create_home_featured_slots"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("articles", sa.Column("class_zh", sa.String(length=200), nullable=True))
    op.add_column("articles", sa.Column("order_zh", sa.String(length=200), nullable=True))
    op.create_index(
        "ix_articles_taxonomy_zh",
        "articles",
        ["class_zh", "order_zh", "family_zh", "genus_zh"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_articles_taxonomy_zh", table_name="articles")
    op.drop_column("articles", "order_zh")
    op.drop_column("articles", "class_zh")
