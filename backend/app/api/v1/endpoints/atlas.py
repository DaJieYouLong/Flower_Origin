from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.atlas import AtlasArticleSummary
from app.schemas.article import PaginatedResponse
from app.services import atlas as atlas_service

router = APIRouter(prefix="/atlas", tags=["atlas"])


@router.get("/articles", response_model=PaginatedResponse[AtlasArticleSummary])
async def list_atlas_articles(
    db: AsyncSession = Depends(get_db),
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    bloom_season: Annotated[list[str] | None, Query()] = None,
    plant_habit: Annotated[str | None, Query(max_length=64)] = None,
    bloom_month_start: Annotated[int | None, Query(ge=1, le=12)] = None,
    bloom_month_end: Annotated[int | None, Query(ge=1, le=12)] = None,
    leaf_phylotaxy: Annotated[str | None, Query(max_length=64)] = None,
    leaf_shape_simple: Annotated[str | None, Query(max_length=64)] = None,
    inflorescence_type: Annotated[str | None, Query(max_length=64)] = None,
    flower_symmetry: Annotated[str | None, Query(max_length=64)] = None,
    flower_colors: Annotated[list[str] | None, Query()] = None,
) -> PaginatedResponse[AtlasArticleSummary]:
    articles, total = await atlas_service.list_atlas_articles(
        db,
        page=page,
        page_size=page_size,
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
    items = [AtlasArticleSummary.from_article(article) for article in articles]
    return PaginatedResponse.build(items, page=page, page_size=page_size, total=total)
