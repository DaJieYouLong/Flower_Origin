from typing import Literal

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.article import Article, ArticleStatus, Tag
from app.models.article_alias import ArticleAlias
from app.services.catalog_filters import build_phenology_morphology_filters

SearchSort = Literal["relevance", "updated_at"]

DEFAULT_SUGGESTIONS: list[str] = [
    "试试搜索「莲」「玫瑰」或学名",
    "前往百科浏览，按标签筛选条目",
    "打开图鉴，按花期与株型浏览",
]

_SNIPPET_RADIUS = 48


def _normalize_query(raw: str | None) -> str:
    if not raw:
        return ""
    return raw.strip()


def _has_structured_filters(
    *,
    tag: str | None,
    family: str | None,
    genus: str | None,
    bloom_season: list[str] | None,
    plant_habit: str | None,
    bloom_month_start: int | None,
    bloom_month_end: int | None,
    leaf_phylotaxy: str | None,
    leaf_shape_simple: str | None,
    leaf_texture: str | None,
    leaf_persistence: str | None,
    inflorescence_type: str | None,
    flower_symmetry: str | None,
    flower_colors: list[str] | None,
    display_roles: list[str] | None,
) -> bool:
    if tag or family or genus:
        return True
    if (
        plant_habit
        or leaf_phylotaxy
        or leaf_shape_simple
        or leaf_texture
        or leaf_persistence
        or inflorescence_type
        or flower_symmetry
    ):
        return True
    if bloom_month_start is not None or bloom_month_end is not None:
        return True
    if bloom_season or flower_colors or display_roles:
        return True
    return False


def _build_match_snippet(article: Article, query: str) -> str | None:
    candidates = [
        article.summary_zh,
        article.title_zh,
        article.scientific_name,
        article.search_document,
    ]
    lowered = query.casefold()
    for candidate in candidates:
        if not candidate:
            continue
        index = candidate.casefold().find(lowered)
        if index < 0:
            continue
        start = max(0, index - _SNIPPET_RADIUS)
        end = min(len(candidate), index + len(query) + _SNIPPET_RADIUS)
        snippet = candidate[start:end].strip()
        if start > 0:
            snippet = f"…{snippet}"
        if end < len(candidate):
            snippet = f"{snippet}…"
        return snippet
    return article.summary_zh


def _text_match_filters(query: str) -> list:
    pattern = f"%{query}%"
    alias_exists = (
        select(ArticleAlias.id)
        .where(
            ArticleAlias.article_id == Article.id,
            ArticleAlias.alias.ilike(pattern),
        )
        .exists()
    )
    return [
        or_(
            Article.title_zh.ilike(pattern),
            Article.scientific_name.ilike(pattern),
            Article.search_document.ilike(pattern),
            alias_exists,
        )
    ]


async def search_articles(
    session: AsyncSession,
    *,
    page: int,
    page_size: int,
    q: str | None = None,
    sort: SearchSort = "relevance",
    tag: str | None = None,
    family: str | None = None,
    genus: str | None = None,
    bloom_season: list[str] | None = None,
    plant_habit: str | None = None,
    bloom_month_start: int | None = None,
    bloom_month_end: int | None = None,
    leaf_phylotaxy: str | None = None,
    leaf_shape_simple: str | None = None,
    leaf_texture: str | None = None,
    leaf_persistence: str | None = None,
    inflorescence_type: str | None = None,
    flower_symmetry: str | None = None,
    flower_colors: list[str] | None = None,
    display_roles: list[str] | None = None,
) -> tuple[list[tuple[Article, str | None]], int, list[str]]:
    query = _normalize_query(q)
    suggestions: list[str] = []

    structured = _has_structured_filters(
        tag=tag,
        family=family,
        genus=genus,
        bloom_season=bloom_season,
        plant_habit=plant_habit,
        bloom_month_start=bloom_month_start,
        bloom_month_end=bloom_month_end,
        leaf_phylotaxy=leaf_phylotaxy,
        leaf_shape_simple=leaf_shape_simple,
        leaf_texture=leaf_texture,
        leaf_persistence=leaf_persistence,
        inflorescence_type=inflorescence_type,
        flower_symmetry=flower_symmetry,
        flower_colors=flower_colors,
        display_roles=display_roles,
    )

    if not query and not structured:
        return [], 0, list(DEFAULT_SUGGESTIONS)

    filters: list = [Article.status == ArticleStatus.published]
    if family:
        filters.append(Article.family_zh == family)
    if genus:
        filters.append(Article.genus_zh == genus)
    if tag:
        filters.append(Tag.slug == tag)
    filters.extend(
        build_phenology_morphology_filters(
            bloom_season=bloom_season,
            plant_habit=plant_habit,
            bloom_month_start=bloom_month_start,
            bloom_month_end=bloom_month_end,
            leaf_phylotaxy=leaf_phylotaxy,
            leaf_shape_simple=leaf_shape_simple,
            leaf_texture=leaf_texture,
            leaf_persistence=leaf_persistence,
            inflorescence_type=inflorescence_type,
            flower_symmetry=flower_symmetry,
            flower_colors=flower_colors,
            display_roles=display_roles,
        )
    )
    if query:
        filters.extend(_text_match_filters(query))

    count_stmt = select(func.count(func.distinct(Article.id))).select_from(Article)
    list_stmt = select(Article).options(selectinload(Article.tags), selectinload(Article.images))
    if tag:
        count_stmt = count_stmt.join(Article.tags)
        list_stmt = list_stmt.join(Article.tags)

    count_stmt = count_stmt.where(*filters)
    total = int(await session.scalar(count_stmt) or 0)

    if query and total == 0:
        suggestions = [
            "精简关键词后重试",
            "前往百科浏览相关标签",
            "在图鉴中按花期或株型筛选",
        ]

    offset = (page - 1) * page_size
    list_stmt = list_stmt.where(*filters)
    if query and sort == "relevance":
        rank = func.greatest(
            func.similarity(func.coalesce(Article.search_document, ""), query),
            func.similarity(Article.title_zh, query),
        )
        list_stmt = list_stmt.order_by(rank.desc(), Article.updated_at.desc(), Article.slug.asc())
    else:
        list_stmt = list_stmt.order_by(Article.updated_at.desc(), Article.slug.asc())

    list_stmt = list_stmt.offset(offset).limit(page_size)
    result = await session.execute(list_stmt)
    articles = list(result.scalars().unique().all())

    rows: list[tuple[Article, str | None]] = []
    for article in articles:
        snippet = _build_match_snippet(article, query) if query else article.summary_zh
        rows.append((article, snippet))

    return rows, total, suggestions
