"""create article_images

Revision ID: 010_create_article_images
Revises: 009_add_scientific_name
Create Date: 2026-05-26

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "010_create_article_images"
down_revision: Union[str, None] = "009_add_scientific_name"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "article_images",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("article_id", sa.UUID(), nullable=False),
        sa.Column("object_key", sa.String(length=512), nullable=False),
        sa.Column("public_url", sa.String(length=2048), nullable=True),
        sa.Column("caption", sa.String(length=500), nullable=True),
        sa.Column("sort_order", sa.Integer(), server_default="0", nullable=False),
        sa.Column("is_cover", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("mime", sa.String(length=64), nullable=False),
        sa.Column("width", sa.Integer(), nullable=True),
        sa.Column("height", sa.Integer(), nullable=True),
        sa.Column("source_url", sa.String(length=2048), nullable=True),
        sa.Column("license", sa.String(length=128), nullable=True),
        sa.Column("checksum", sa.String(length=128), nullable=True),
        sa.Column("imported_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["article_id"], ["articles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_article_images_article_sort",
        "article_images",
        ["article_id", "sort_order"],
        unique=False,
    )
    op.create_index(
        "uq_article_images_one_cover",
        "article_images",
        ["article_id"],
        unique=True,
        postgresql_where=sa.text("is_cover = true"),
    )


def downgrade() -> None:
    op.drop_index("uq_article_images_one_cover", table_name="article_images")
    op.drop_index("ix_article_images_article_sort", table_name="article_images")
    op.drop_table("article_images")
