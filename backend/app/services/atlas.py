from sqlalchemy import Integer, and_, cast, exists, func, or_, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.sql.elements import ColumnElement

from app.models.article import Article, ArticleStatus
from app.models.article_image import ArticleImage


def _normalize_multi(values: list[str] | None) -> list[str]:
    if not values:
        return []
    out: list[str] = []
    for raw in values:
        for part in raw.split(","):
            part = part.strip()
            if part:
                out.append(part)
    return out


def _atlas_eligible_filter() -> ColumnElement[bool]:
    """条目共备图鉴维度数据（M2：无 article_images 时用 JSONB 录入判定）。"""
    empty_array = cast("[]", JSONB)
    season_tags = func.coalesce(Article.phenology["bloom_season_tags"], empty_array)
    has_season_tags = func.jsonb_array_length(season_tags) > 0
    has_month_range = and_(
        Article.phenology["bloom_month_start"].astext.isnot(None),
        Article.phenology["bloom_month_end"].astext.isnot(None),
    )
    has_habit = Article.morphology["plant_habit"].astext.isnot(None)
    has_images = exists(select(ArticleImage.id).where(ArticleImage.article_id == Article.id))
    return or_(has_season_tags, has_month_range, has_habit, has_images)


def _build_atlas_filters(
    *,
    bloom_season: list[str] | None,
    plant_habit: str | None,
    bloom_month_start: int | None,
    bloom_month_end: int | None,
    leaf_phylotaxy: str | None,
    leaf_shape_simple: str | None,
    inflorescence_type: str | None,
    flower_symmetry: str | None,
    flower_colors: list[str] | None,
) -> list[ColumnElement[bool]]:
    filters: list[ColumnElement[bool]] = [
        Article.status == ArticleStatus.published,
        _atlas_eligible_filter(),
    ]

    seasons = _normalize_multi(bloom_season)
    if seasons:
        filters.append(
            or_(*[Article.phenology["bloom_season_tags"].contains([season]) for season in seasons])
        )

    if plant_habit:
        filters.append(Article.morphology["plant_habit"].astext == plant_habit)

    if bloom_month_start is not None:
        filters.append(cast(Article.phenology["bloom_month_start"].astext, Integer) == bloom_month_start)

    if bloom_month_end is not None:
        filters.append(cast(Article.phenology["bloom_month_end"].astext, Integer) == bloom_month_end)

    if leaf_phylotaxy:
        filters.append(Article.morphology["leaf_phylotaxy"].astext == leaf_phylotaxy)

    if leaf_shape_simple:
        filters.append(Article.morphology["leaf_shape_simple"].astext == leaf_shape_simple)

    if inflorescence_type:
        filters.append(Article.morphology["inflorescence_type"].astext == inflorescence_type)

    if flower_symmetry:
        filters.append(Article.morphology["flower_symmetry"].astext == flower_symmetry)

    colors = _normalize_multi(flower_colors)
    if colors:
        filters.append(
            or_(*[Article.morphology["flower_colors"].contains([color]) for color in colors])
        )

    return filters


async def list_atlas_articles(
    session: AsyncSession,
    *,
    page: int,
    page_size: int,
    bloom_season: list[str] | None = None,
    plant_habit: str | None = None,
    bloom_month_start: int | None = None,
    bloom_month_end: int | None = None,
    leaf_phylotaxy: str | None = None,
    leaf_shape_simple: str | None = None,
    inflorescence_type: str | None = None,
    flower_symmetry: str | None = None,
    flower_colors: list[str] | None = None,
) -> tuple[list[Article], int]:
    filters = _build_atlas_filters(
        bloom_season=bloom_season,
        plant_habit=plant_habit,
        bloom_month_start=bloom_month_start,
        bloom_month_end=bloom_month_end,
        leaf_phylotaxy=leaf_phylotaxy,
        leaf_shape_simple=leaf_shape_simple,
        inflorescence_type=inflorescence_type,
        flower_symmetry=flower_symmetry,
        flower_colors=flower_colors,
    )

    count_stmt = select(func.count(Article.id)).where(*filters)
    total = int(await session.scalar(count_stmt) or 0)

    offset = (page - 1) * page_size
    stmt = (
        select(Article)
        .options(selectinload(Article.tags))
        .where(*filters)
        .order_by(Article.updated_at.desc(), Article.slug.asc())
        .offset(offset)
        .limit(page_size)
    )

    result = await session.execute(stmt)
    return list(result.scalars().all()), total
