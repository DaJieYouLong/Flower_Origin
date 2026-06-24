from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.article import ArticleSummary, PaginatedResponse
from app.schemas.browse import BrowseTaxonomyFacets
from app.services import browse as browse_service

router = APIRouter(prefix="/browse", tags=["browse"])


@router.get("/articles", response_model=PaginatedResponse[ArticleSummary])
async def list_browse_articles(
    db: AsyncSession = Depends(get_db),
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    taxon_class: Annotated[str | None, Query(max_length=200)] = None,
    taxon_order: Annotated[str | None, Query(max_length=200)] = None,
    family: Annotated[str | None, Query(max_length=200)] = None,
    genus: Annotated[str | None, Query(max_length=200)] = None,
    topic: Annotated[str | None, Query(max_length=100)] = None,
) -> PaginatedResponse[ArticleSummary]:
    articles, total = await browse_service.list_browse_articles(
        db,
        page=page,
        page_size=page_size,
        taxon_class=taxon_class,
        taxon_order=taxon_order,
        family=family,
        genus=genus,
        topic=topic,
    )
    items = [ArticleSummary.from_article(article) for article in articles]
    return PaginatedResponse.build(items, page=page, page_size=page_size, total=total)


@router.get("/taxonomy/facets", response_model=BrowseTaxonomyFacets)
async def get_browse_taxonomy_facets(
    db: AsyncSession = Depends(get_db),
    taxon_class: Annotated[str | None, Query(max_length=200)] = None,
    taxon_order: Annotated[str | None, Query(max_length=200)] = None,
    family: Annotated[str | None, Query(max_length=200)] = None,
) -> BrowseTaxonomyFacets:
    data = await browse_service.list_taxonomy_facets(
        db,
        taxon_class=taxon_class,
        taxon_order=taxon_order,
        family=family,
    )
    return BrowseTaxonomyFacets.model_validate(data)
