from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.botanical_enums import CALENDAR_SEASONS
from app.db.session import get_db
from app.schemas.article import PaginatedResponse
from app.schemas.calendar import CalendarArticleSummary
from app.services import calendar as calendar_service

router = APIRouter(prefix="/calendar", tags=["calendar"])


@router.get("/articles", response_model=PaginatedResponse[CalendarArticleSummary])
async def list_calendar_articles(
    db: AsyncSession = Depends(get_db),
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    month: Annotated[int | None, Query(ge=1, le=12)] = None,
    season: Annotated[str | None, Query(max_length=8)] = None,
) -> PaginatedResponse[CalendarArticleSummary]:
    if season is not None and season not in CALENDAR_SEASONS:
        season = None
    articles, total = await calendar_service.list_calendar_articles(
        db,
        page=page,
        page_size=page_size,
        month=month,
        season=season,
    )
    items = [CalendarArticleSummary.from_article(article) for article in articles]
    return PaginatedResponse.build(items, page=page, page_size=page_size, total=total)
