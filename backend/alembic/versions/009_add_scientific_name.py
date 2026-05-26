"""add articles.scientific_name

Revision ID: 009_add_scientific_name
Revises: 008_create_slug_redirects
Create Date: 2026-05-26

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "009_add_scientific_name"
down_revision: Union[str, None] = "008_create_slug_redirects"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("articles", sa.Column("scientific_name", sa.String(length=500), nullable=True))
    op.create_index("ix_articles_scientific_name", "articles", ["scientific_name"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_articles_scientific_name", table_name="articles")
    op.drop_column("articles", "scientific_name")
