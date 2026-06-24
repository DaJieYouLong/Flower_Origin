from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.deps import require_admin
from app.db.session import get_db
from app.models.article import ArticleStatus
from app.models.user import User
from app.schemas.admin_article import (
    ArticleAdminDetail,
    ArticleAdminListItem,
    ArticleCreateRequest,
    ArticleUpdateRequest,
)
from app.schemas.article import PaginatedResponse
from app.services import admin_article as admin_article_service
from app.services import cache_purge as cache_purge_service

router = APIRouter(prefix="/admin/articles", tags=["admin-articles"])


async def _purge_after_article_change(
    *,
    settings: Settings,
    article,
    old_slug: str | None = None,
    was_published: bool = False,
) -> None:
    if article.status == ArticleStatus.published:
        await cache_purge_service.maybe_purge_article(
            settings=settings,
            slug=article.slug,
            article_id=article.id,
        )
    if was_published and old_slug and old_slug != article.slug:
        await cache_purge_service.maybe_purge_article(
            settings=settings,
            slug=old_slug,
            article_id=article.id,
        )
    elif was_published and article.status != ArticleStatus.published:
        slug = old_slug or article.slug
        await cache_purge_service.maybe_purge_article(
            settings=settings,
            slug=slug,
            article_id=article.id,
        )


@router.get("", response_model=PaginatedResponse[ArticleAdminListItem])
async def list_articles(
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    status: Annotated[ArticleStatus | None, Query()] = None,
) -> PaginatedResponse[ArticleAdminListItem]:
    articles, total = await admin_article_service.list_articles(
        db,
        page=page,
        page_size=page_size,
        status=status,
    )
    items = [ArticleAdminListItem.model_validate(article) for article in articles]
    return PaginatedResponse.build(items, page=page, page_size=page_size, total=total)


@router.get("/{article_id}", response_model=ArticleAdminDetail)
async def get_article(
    article_id: UUID,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> ArticleAdminDetail:
    article = await admin_article_service.get_article_by_id(db, article_id)
    if article is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="article_not_found")
    return ArticleAdminDetail.from_article(article)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ArticleAdminDetail)
async def create_article(
    body: ArticleCreateRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    _admin: User = Depends(require_admin),
) -> ArticleAdminDetail:
    article = await admin_article_service.create_article(
        db,
        slug=body.slug,
        title_zh=body.title_zh,
        body_zh=body.body_zh,
        status=body.status,
        settings=settings,
        summary_zh=body.summary_zh,
        family_zh=body.family_zh,
        genus_zh=body.genus_zh,
        class_zh=body.class_zh,
        order_zh=body.order_zh,
        scientific_name=body.scientific_name,
        care=body.care,
        sources=body.sources,
        aliases=body.aliases,
    )
    if article.status == ArticleStatus.published:
        await cache_purge_service.maybe_purge_article(
            settings=settings,
            slug=article.slug,
            article_id=article.id,
        )
    return ArticleAdminDetail.from_article(article)


@router.patch("/{article_id}", response_model=ArticleAdminDetail)
async def update_article(
    article_id: UUID,
    body: ArticleUpdateRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    _admin: User = Depends(require_admin),
) -> ArticleAdminDetail:
    article = await admin_article_service.get_article_by_id(db, article_id)
    if article is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="article_not_found")

    old_slug = article.slug
    was_published = article.status == ArticleStatus.published

    article = await admin_article_service.update_article(
        db,
        article,
        slug=body.slug,
        title_zh=body.title_zh,
        body_zh=body.body_zh,
        status=body.status,
        settings=settings,
        summary_zh=body.summary_zh,
        family_zh=body.family_zh,
        genus_zh=body.genus_zh,
        class_zh=body.class_zh,
        order_zh=body.order_zh,
        scientific_name=body.scientific_name,
        care=body.care,
        sources=body.sources,
        aliases=body.aliases,
    )
    await _purge_after_article_change(
        settings=settings,
        article=article,
        old_slug=old_slug,
        was_published=was_published,
    )
    return ArticleAdminDetail.from_article(article)


@router.delete("/{article_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_article(
    article_id: UUID,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    _admin: User = Depends(require_admin),
) -> None:
    article = await admin_article_service.get_article_by_id(db, article_id)
    if article is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="article_not_found")
    old_slug = article.slug
    was_published = article.status == ArticleStatus.published
    await admin_article_service.offline_article(db, article)
    if was_published:
        await cache_purge_service.maybe_purge_article(
            settings=settings,
            slug=old_slug,
            article_id=article_id,
        )
