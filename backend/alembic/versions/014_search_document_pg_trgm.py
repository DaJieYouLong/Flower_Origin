"""add search_document with pg_trgm GIN index

Revision ID: 014_search_document_pg_trgm
Revises: 013_create_audit_log
Create Date: 2026-05-26

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "014_search_document_pg_trgm"
down_revision: Union[str, None] = "013_create_audit_log"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    op.add_column("articles", sa.Column("search_document", sa.Text(), nullable=True))
    op.execute(
        """
        UPDATE articles AS a
        SET search_document = trim(both FROM concat_ws(
            ' ',
            a.title_zh,
            a.summary_zh,
            a.scientific_name,
            a.family_zh,
            a.genus_zh,
            left(a.body_zh, 2000),
            (
                SELECT string_agg(aa.alias, ' ' ORDER BY aa.sort_order)
                FROM article_aliases AS aa
                WHERE aa.article_id = a.id
            )
        ))
        """
    )
    op.execute(
        """
        CREATE INDEX ix_articles_search_document_trgm
        ON articles
        USING gin (search_document gin_trgm_ops)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_articles_search_document_trgm")
    op.drop_column("articles", "search_document")
