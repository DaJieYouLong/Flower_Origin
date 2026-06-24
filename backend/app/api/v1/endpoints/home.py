from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.db.session import get_db
from app.schemas.home_featured import HomeFeaturedPublicResponse
from app.services import home_featured as home_featured_service

router = APIRouter(prefix="/home", tags=["home"])


@router.get(
    "/featured",
    response_model=HomeFeaturedPublicResponse,
    summary="首页全屏策展章节（FR-HOME-01）",
)
async def get_home_featured(
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> HomeFeaturedPublicResponse:
    items = await home_featured_service.list_public_slots(db, settings=settings)
    return HomeFeaturedPublicResponse(items=items)
