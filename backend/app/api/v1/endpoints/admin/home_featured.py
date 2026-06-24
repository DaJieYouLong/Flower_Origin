from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.deps import require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.home_featured import (
    HomeFeaturedAdminListResponse,
    HomeFeaturedPreviewRequest,
    HomeFeaturedPublicResponse,
    HomeFeaturedReplaceRequest,
)
from app.services import audit as audit_service
from app.services import cache_purge as cache_purge_service
from app.services import home_featured as home_featured_service

router = APIRouter(prefix="/admin/home", tags=["admin-home"])


@router.get(
    "/featured",
    response_model=HomeFeaturedAdminListResponse,
    summary="Admin 读取首页槽位列表",
)
async def admin_list_home_featured(
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> HomeFeaturedAdminListResponse:
    items = await home_featured_service.list_admin_slots(db)
    return HomeFeaturedAdminListResponse(items=items)


@router.put(
    "/featured",
    response_model=HomeFeaturedAdminListResponse,
    summary="Admin 整表替换首页槽位",
)
async def admin_replace_home_featured(
    body: HomeFeaturedReplaceRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    admin: User = Depends(require_admin),
) -> HomeFeaturedAdminListResponse:
    items = await home_featured_service.replace_all_slots(db, items=body.slots)
    await audit_service.append_audit_log(
        db,
        actor_id=admin.id,
        action="home_featured.replace",
        target_type="home_featured",
        target_id=admin.id,
        payload={"slot_count": len(items)},
    )
    await db.commit()
    await cache_purge_service.maybe_purge_home(settings=settings)
    return HomeFeaturedAdminListResponse(items=items)


@router.post(
    "/featured/preview",
    response_model=HomeFeaturedPublicResponse,
    summary="Admin 预览首页槽位（不落库）",
)
async def admin_preview_home_featured(
    body: HomeFeaturedPreviewRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    _admin: User = Depends(require_admin),
) -> HomeFeaturedPublicResponse:
    items = await home_featured_service.preview_slots(db, settings=settings, items=body.slots)
    return HomeFeaturedPublicResponse(items=items)
