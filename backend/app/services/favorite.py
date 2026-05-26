from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.article import Article, ArticleStatus
from app.models.personalization import Favorite
from app.schemas.article import ArticleSummary


async def list_favorites(
    session: AsyncSession,
    *,
    user_id: UUID,
    page: int,
    page_size: int,
) -> tuple[list[tuple[Favorite, Article]], int]:
    filters = [
        Favorite.user_id == user_id,
        Article.status == ArticleStatus.published,
    ]

    count_stmt = (
        select(func.count(Favorite.article_id))
        .select_from(Favorite)
        .join(Article, Favorite.article_id == Article.id)
        .where(*filters)
    )
    total = int(await session.scalar(count_stmt) or 0)

    offset = (page - 1) * page_size
    stmt = (
        select(Favorite, Article)
        .join(Article, Favorite.article_id == Article.id)
        .options(selectinload(Article.tags))
        .where(*filters)
        .order_by(Favorite.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    result = await session.execute(stmt)
    rows = list(result.all())
    return rows, total


async def get_favorite(
    session: AsyncSession,
    *,
    user_id: UUID,
    article_id: UUID,
) -> Favorite | None:
    stmt = select(Favorite).where(
        Favorite.user_id == user_id,
        Favorite.article_id == article_id,
    )
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def add_favorite(session: AsyncSession, *, user_id: UUID, article: Article) -> Favorite:
    favorite = Favorite(user_id=user_id, article_id=article.id)
    session.add(favorite)
    await session.flush()
    return favorite


async def remove_favorite(session: AsyncSession, *, user_id: UUID, article_id: UUID) -> None:
    favorite = await get_favorite(session, user_id=user_id, article_id=article_id)
    if favorite is not None:
        await session.delete(favorite)


def favorite_item_from_row(favorite: Favorite, article: Article) -> dict:
    return {
        "favorited_at": favorite.created_at,
        "article": ArticleSummary.model_validate(article),
    }
