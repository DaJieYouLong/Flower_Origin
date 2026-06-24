"""Shared list filters for browse / atlas / calendar / search."""

from sqlalchemy import Integer, and_, cast, exists, func, or_, select
from sqlalchemy.sql.elements import ColumnElement

from app.core.botanical_enums import CALENDAR_SEASONS, MONTH_TO_SEASON
from app.models.article import Article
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


def _jsonb_is_nonempty_array(field: ColumnElement) -> ColumnElement[bool]:
    return and_(
        func.jsonb_typeof(field) == "array",
        func.jsonb_array_length(field) > 0,
    )


def _jsonb_array_contains(field: ColumnElement, value: str) -> ColumnElement[bool]:
    return and_(
        func.jsonb_typeof(field) == "array",
        field.contains([value]),
    )


def has_atlas_media_filter() -> ColumnElement[bool]:
    return exists(select(ArticleImage.id).where(ArticleImage.article_id == Article.id))


def calendar_eligible_filter() -> ColumnElement[bool]:
    has_season_tags = _jsonb_is_nonempty_array(Article.phenology["bloom_season_tags"])
    has_month_range = and_(
        Article.phenology["bloom_month_start"].astext.isnot(None),
        Article.phenology["bloom_month_end"].astext.isnot(None),
    )
    return or_(has_season_tags, has_month_range)


def build_morphology_filters(
    *,
    plant_habit: str | None,
    leaf_phylotaxy: str | None,
    leaf_shape_simple: str | None,
    leaf_texture: str | None,
    leaf_persistence: str | None,
    inflorescence_type: str | None,
    flower_symmetry: str | None,
    flower_colors: list[str] | None,
    display_roles: list[str] | None,
) -> list[ColumnElement[bool]]:
    filters: list[ColumnElement[bool]] = []

    if plant_habit:
        filters.append(Article.morphology["plant_habit"].astext == plant_habit)
    if leaf_phylotaxy:
        filters.append(Article.morphology["leaf_phylotaxy"].astext == leaf_phylotaxy)
    if leaf_shape_simple:
        filters.append(Article.morphology["leaf_shape_simple"].astext == leaf_shape_simple)
    if leaf_texture:
        filters.append(Article.morphology["leaf_texture"].astext == leaf_texture)
    if leaf_persistence:
        filters.append(Article.morphology["leaf_persistence"].astext == leaf_persistence)
    if inflorescence_type:
        filters.append(Article.morphology["inflorescence_type"].astext == inflorescence_type)
    if flower_symmetry:
        filters.append(Article.morphology["flower_symmetry"].astext == flower_symmetry)

    colors = _normalize_multi(flower_colors)
    if colors:
        filters.append(
            or_(*[_jsonb_array_contains(Article.morphology["flower_colors"], color) for color in colors])
        )

    roles = _normalize_multi(display_roles)
    if roles:
        filters.append(
            or_(*[_jsonb_array_contains(Article.morphology["display_roles"], role) for role in roles])
        )

    return filters


def _month_range_contains(month: int) -> ColumnElement[bool]:
    start = cast(Article.phenology["bloom_month_start"].astext, Integer)
    end = cast(Article.phenology["bloom_month_end"].astext, Integer)
    within_same_year = and_(start <= end, start <= month, month <= end)
    cross_year = and_(start > end, or_(month >= start, month <= end))
    return and_(
        Article.phenology["bloom_month_start"].astext.isnot(None),
        Article.phenology["bloom_month_end"].astext.isnot(None),
        or_(within_same_year, cross_year),
    )


def build_calendar_phenology_filters(
    *,
    month: int | None,
    season: str | None,
) -> list[ColumnElement[bool]]:
    filters: list[ColumnElement[bool]] = [calendar_eligible_filter()]

    if season:
        if season not in CALENDAR_SEASONS:
            return filters
        filters.append(_jsonb_array_contains(Article.phenology["bloom_season_tags"], season))
        return filters

    if month is not None:
        inferred = MONTH_TO_SEASON.get(month)
        month_match = or_(
            _month_range_contains(month),
            *(
                [_jsonb_array_contains(Article.phenology["bloom_season_tags"], inferred)]
                if inferred
                else []
            ),
            _jsonb_array_contains(Article.phenology["bloom_season_tags"], "全年"),
            _jsonb_array_contains(Article.phenology["bloom_season_tags"], "多季"),
        )
        filters.append(month_match)

    return filters


def build_phenology_morphology_filters(
    *,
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
) -> list[ColumnElement[bool]]:
    """Search: optional combined phenology + morphology filters."""
    filters: list[ColumnElement[bool]] = []

    seasons = _normalize_multi(bloom_season)
    if seasons:
        filters.append(
            or_(*[_jsonb_array_contains(Article.phenology["bloom_season_tags"], season) for season in seasons])
        )

    if bloom_month_start is not None:
        filters.append(cast(Article.phenology["bloom_month_start"].astext, Integer) == bloom_month_start)

    if bloom_month_end is not None:
        filters.append(cast(Article.phenology["bloom_month_end"].astext, Integer) == bloom_month_end)

    filters.extend(
        build_morphology_filters(
            plant_habit=plant_habit,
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

    return filters
