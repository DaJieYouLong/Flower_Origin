from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.article import Article, ArticleStatus, Tag
from app.models.article_slug_redirect import ArticleSlugRedirect


async def get_published_article_by_slug(session: AsyncSession, slug: str) -> Article | None:
    stmt = (
        select(Article)
        .options(
            selectinload(Article.tags),
            selectinload(Article.aliases),
            selectinload(Article.images),
        )
        .where(
            Article.slug == slug,
            Article.status == ArticleStatus.published,
        )
    )
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def get_slug_redirect(session: AsyncSession, old_slug: str) -> ArticleSlugRedirect | None:
    stmt = select(ArticleSlugRedirect).where(ArticleSlugRedirect.old_slug == old_slug)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def get_published_article_by_id(session: AsyncSession, article_id: UUID) -> Article | None:
    stmt = select(Article).options(selectinload(Article.tags)).where(
        Article.id == article_id,
        Article.status == ArticleStatus.published,
    )
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


def _published_filters(
    *,
    tag: str | None,
    family: str | None,
    genus: str | None,
) -> list:
    filters = [Article.status == ArticleStatus.published]
    if family:
        filters.append(Article.family_zh == family)
    if genus:
        filters.append(Article.genus_zh == genus)
    if tag:
        filters.append(Tag.slug == tag)
    return filters


async def list_published_articles(
    session: AsyncSession,
    *,
    page: int,
    page_size: int,
    tag: str | None = None,
    family: str | None = None,
    genus: str | None = None,
) -> tuple[list[Article], int]:
    filters = _published_filters(tag=tag, family=family, genus=genus)

    count_stmt = select(func.count(func.distinct(Article.id))).select_from(Article)
    if tag:
        count_stmt = count_stmt.join(Article.tags)
    count_stmt = count_stmt.where(*filters)
    total = int(await session.scalar(count_stmt) or 0)

    offset = (page - 1) * page_size
    stmt = select(Article).options(selectinload(Article.tags))
    if tag:
        stmt = stmt.join(Article.tags)
    stmt = (
        stmt.where(*filters)
        .order_by(Article.updated_at.desc(), Article.slug.asc())
        .offset(offset)
        .limit(page_size)
    )

    result = await session.execute(stmt)
    articles = list(result.scalars().unique().all())
    return articles, total
