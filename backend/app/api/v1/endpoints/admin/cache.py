import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.deps import require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.admin_article import PurgeArticleRequest, PurgeArticleResponse
from app.services import admin_article as admin_article_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin/cache", tags=["admin-cache"])


@router.post(
    "/purge-article",
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
    response_model=PurgeArticleResponse,
    summary="请求失效条目前台缓存（FR-ADM-05）",
    description="开发环境返回 501 并写日志；staging 起接入 Hosting/CDN purge。",
)
async def purge_article_cache(
    body: PurgeArticleRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    _admin: User = Depends(require_admin),
) -> PurgeArticleResponse:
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

    logger.info(
        "ISR purge requested (not configured): slug=%s article_id=%s env=%s",
        slug,
        article_id,
        settings.environment,
    )

    return PurgeArticleResponse(
        status="not_implemented",
        message="purge_not_configured",
        slug=slug,
        article_id=article_id,
    )
