import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.deps import require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.admin_article import PurgeArticleRequest, PurgeArticleResponse
from app.services import admin_article as admin_article_service
from app.services import cache_purge as cache_purge_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin/cache", tags=["admin-cache"])


@router.post(
    "/purge-article",
    response_model=PurgeArticleResponse,
    summary="请求失效条目前台缓存（FR-ADM-05）",
    description="开发环境默认 501；配置 PURGE_WEBHOOK_SECRET 后向 Nuxt 内部端点发送失效请求。",
    responses={
        200: {"description": "purge webhook 已调用"},
        501: {"description": "purge 未配置（开发默认）"},
        502: {"description": "purge webhook 调用失败"},
    },
)
async def purge_article_cache(
    body: PurgeArticleRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    _admin: User = Depends(require_admin),
) -> JSONResponse:
    if not body.slug and not body.article_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="slug_or_article_id_required",
        )

    slug = body.slug
    article_id = body.article_id

    if slug is None and article_id is not None:
        article = await admin_article_service.get_article_by_id(db, article_id)
        if article is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="article_not_found")
        slug = article.slug

    assert slug is not None
    outcome = await cache_purge_service.purge_article_cache(
        settings=settings,
        slug=slug,
        article_id=article_id,
    )
    return JSONResponse(
        status_code=outcome.status_code,
        content=outcome.body.model_dump(mode="json"),
    )


@router.post(
    "/purge-home",
    response_model=PurgeArticleResponse,
    summary="请求失效首页缓存（FR-HOME-03）",
    responses={
        200: {"description": "purge webhook 已调用"},
        501: {"description": "purge 未配置（开发默认）"},
        502: {"description": "purge webhook 调用失败"},
    },
)
async def purge_home_cache(
    settings: Settings = Depends(get_settings),
    _admin: User = Depends(require_admin),
) -> JSONResponse:
    outcome = await cache_purge_service.purge_home_cache(settings=settings)
    return JSONResponse(
        status_code=outcome.status_code,
        content=outcome.body.model_dump(mode="json"),
    )
