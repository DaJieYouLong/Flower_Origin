from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.article import ArticleSummary
from app.schemas.search import SearchResponse, SearchResultItem
from app.services import search as search_service

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=SearchResponse)
async def search(
    db: AsyncSession = Depends(get_db),
    q: Annotated[str | None, Query(max_length=128)] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    sort: Annotated[Literal["relevance", "updated_at"], Query()] = "relevance",
    tag: Annotated[str | None, Query(max_length=100)] = None,
    family: Annotated[str | None, Query(max_length=200)] = None,
    genus: Annotated[str | None, Query(max_length=200)] = None,
    bloom_season: Annotated[list[str] | None, Query()] = None,
    plant_habit: Annotated[str | None, Query(max_length=64)] = None,
    bloom_month_start: Annotated[int | None, Query(ge=1, le=12)] = None,
    bloom_month_end: Annotated[int | None, Query(ge=1, le=12)] = None,
    leaf_phylotaxy: Annotated[str | None, Query(max_length=64)] = None,
    leaf_shape_simple: Annotated[str | None, Query(max_length=64)] = None,
    leaf_texture: Annotated[str | None, Query(max_length=64)] = None,
    leaf_persistence: Annotated[str | None, Query(max_length=64)] = None,
    inflorescence_type: Annotated[str | None, Query(max_length=64)] = None,
    flower_symmetry: Annotated[str | None, Query(max_length=64)] = None,
    flower_colors: Annotated[list[str] | None, Query()] = None,
    display_roles: Annotated[list[str] | None, Query()] = None,
) -> SearchResponse:
    rows, total, suggestions = await search_service.search_articles(
        db,
        page=page,
        page_size=page_size,
        q=q,
        sort=sort,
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
    items = [
        SearchResultItem(
            **ArticleSummary.from_article(article).model_dump(),
            match_snippet=snippet,
        )
        for article, snippet in rows
    ]
    return SearchResponse.build(
        items,
        page=page,
        page_size=page_size,
        total=total,
        suggestions=suggestions,
    )
