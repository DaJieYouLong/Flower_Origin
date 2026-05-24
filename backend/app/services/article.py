from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.article import Article, ArticleStatus


async def get_published_article_by_slug(session: AsyncSession, slug: str) -> Article | None:
    stmt = select(Article).where(
        Article.slug == slug,
        Article.status == ArticleStatus.published,
    )
    result = await session.execute(stmt)
    return result.scalar_one_or_none()
