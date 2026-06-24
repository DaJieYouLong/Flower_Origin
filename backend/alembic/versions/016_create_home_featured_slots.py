"""create home_featured_slots for homepage curation

Revision ID: 016_create_home_featured_slots
Revises: 015_submitter_nullable
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "016_create_home_featured_slots"
down_revision: Union[str, None] = "015_submitter_nullable"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "home_featured_slots",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("article_id", sa.UUID(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("is_enabled", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("display_name_zh", sa.String(length=32), nullable=True),
        sa.Column("epigraph_zh", sa.String(length=32), nullable=True),
        sa.Column("floriography_zh", sa.String(length=64), nullable=True),
        sa.Column("whisper_zh", sa.String(length=140), nullable=True),
        sa.Column("persona_zh", sa.String(length=320), nullable=True),
        sa.Column("habit_whisper_zh", sa.String(length=80), nullable=True),
        sa.Column("region_whisper_zh", sa.String(length=120), nullable=True),
        sa.Column("cta_label_zh", sa.String(length=16), nullable=True),
        sa.Column("cover_object_key", sa.String(length=512), nullable=True),
        sa.Column("cover_alt_zh", sa.String(length=120), nullable=True),
        sa.Column("cover_fallback_css", sa.String(length=256), nullable=True),
        sa.Column("cover_focal_point", sa.String(length=32), server_default="center", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["article_id"], ["articles.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_home_featured_sort",
        "home_featured_slots",
        ["is_enabled", "sort_order"],
    )
    op.create_index("ix_home_featured_article", "home_featured_slots", ["article_id"])


def downgrade() -> None:
    op.drop_index("ix_home_featured_article", table_name="home_featured_slots")
    op.drop_index("ix_home_featured_sort", table_name="home_featured_slots")
    op.drop_table("home_featured_slots")
