from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.article import Article, ArticleStatus, Tag


def _browse_filters(
    *,
    taxon_class: str | None,
    taxon_order: str | None,
    family: str | None,
    genus: str | None,
    topic: str | None,
) -> list:
    filters = [Article.status == ArticleStatus.published]
    if taxon_class:
        filters.append(Article.class_zh == taxon_class)
    if taxon_order:
        filters.append(Article.order_zh == taxon_order)
    if family:
        filters.append(Article.family_zh == family)
    if genus:
        filters.append(Article.genus_zh == genus)
    if topic:
        filters.append(Tag.slug == topic)
    return filters


async def list_browse_articles(
    session: AsyncSession,
    *,
    page: int,
    page_size: int,
    taxon_class: str | None = None,
    taxon_order: str | None = None,
    family: str | None = None,
    genus: str | None = None,
    topic: str | None = None,
) -> tuple[list[Article], int]:
    filters = _browse_filters(
        taxon_class=taxon_class,
        taxon_order=taxon_order,
        family=family,
        genus=genus,
        topic=topic,
    )

    count_stmt = select(func.count(func.distinct(Article.id))).select_from(Article)
    if topic:
        count_stmt = count_stmt.join(Article.tags)
    count_stmt = count_stmt.where(*filters)
    total = int(await session.scalar(count_stmt) or 0)

    offset = (page - 1) * page_size
    stmt = select(Article).options(selectinload(Article.tags), selectinload(Article.images))
    if topic:
        stmt = stmt.join(Article.tags)
    stmt = (
        stmt.where(*filters)
        .order_by(Article.updated_at.desc(), Article.slug.asc())
        .offset(offset)
        .limit(page_size)
    )

    result = await session.execute(stmt)
    return list(result.scalars().unique().all()), total


async def list_taxonomy_facets(
    session: AsyncSession,
    *,
    taxon_class: str | None = None,
    taxon_order: str | None = None,
    family: str | None = None,
) -> dict[str, list[str]]:
    async def distinct(column, prefix_filters: list) -> list[str]:
        filters = [Article.status == ArticleStatus.published, column.isnot(None), *prefix_filters]
        stmt = select(column).where(*filters).distinct().order_by(column.asc())
        result = await session.execute(stmt)
        return [row[0] for row in result.all() if row[0]]

    class_filters: list = []
    order_filters: list = []
    family_filters: list = []
    genus_filters: list = []

    if taxon_class:
        order_filters.append(Article.class_zh == taxon_class)
        family_filters.append(Article.class_zh == taxon_class)
        genus_filters.append(Article.class_zh == taxon_class)
    if taxon_order:
        family_filters.append(Article.order_zh == taxon_order)
        genus_filters.append(Article.order_zh == taxon_order)
    if family:
        genus_filters.append(Article.family_zh == family)

    return {
        "taxon_class": await distinct(Article.class_zh, class_filters),
        "taxon_order": await distinct(Article.order_zh, order_filters),
        "family": await distinct(Article.family_zh, family_filters),
        "genus": await distinct(Article.genus_zh, genus_filters),
    }
