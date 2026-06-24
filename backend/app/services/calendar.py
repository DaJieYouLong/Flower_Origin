from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.article import Article, ArticleStatus
from app.services.catalog_filters import build_calendar_phenology_filters


async def list_calendar_articles(
    session: AsyncSession,
    *,
    page: int,
    page_size: int,
    month: int | None = None,
    season: str | None = None,
) -> tuple[list[Article], int]:
    filters = [
        Article.status == ArticleStatus.published,
        *build_calendar_phenology_filters(month=month, season=season),
    ]

    count_stmt = select(func.count(Article.id)).where(*filters)
    total = int(await session.scalar(count_stmt) or 0)

    offset = (page - 1) * page_size
    stmt = (
        select(Article)
        .options(selectinload(Article.tags), selectinload(Article.images))
        .where(*filters)
        .order_by(Article.updated_at.desc(), Article.slug.asc())
        .offset(offset)
        .limit(page_size)
    )

    result = await session.execute(stmt)
    return list(result.scalars().all()), total
