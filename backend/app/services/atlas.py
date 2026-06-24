from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.article import Article, ArticleStatus
from app.services.catalog_filters import build_morphology_filters, has_atlas_media_filter


async def list_atlas_articles(
    session: AsyncSession,
    *,
    page: int,
    page_size: int,
    plant_habit: str | None = None,
    leaf_phylotaxy: str | None = None,
    leaf_shape_simple: str | None = None,
    leaf_texture: str | None = None,
    leaf_persistence: str | None = None,
    inflorescence_type: str | None = None,
    flower_symmetry: str | None = None,
    flower_colors: list[str] | None = None,
    display_roles: list[str] | None = None,
) -> tuple[list[Article], int]:
    filters = [
        Article.status == ArticleStatus.published,
        has_atlas_media_filter(),
        *build_morphology_filters(
            plant_habit=plant_habit,
            leaf_phylotaxy=leaf_phylotaxy,
            leaf_shape_simple=leaf_shape_simple,
            leaf_texture=leaf_texture,
            leaf_persistence=leaf_persistence,
            inflorescence_type=inflorescence_type,
            flower_symmetry=flower_symmetry,
            flower_colors=flower_colors,
            display_roles=display_roles,
        ),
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
