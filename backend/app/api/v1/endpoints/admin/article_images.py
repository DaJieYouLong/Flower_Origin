from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.deps import require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.media import ArticleImageAttachRequest, ArticleImageOut, ArticleImageUpdateRequest
from app.services import admin_article as admin_article_service
from app.services import article_image as article_image_service

router = APIRouter(prefix="/admin/articles", tags=["admin-article-images"])


@router.post(
    "/{article_id}/images",
    status_code=status.HTTP_201_CREATED,
    response_model=ArticleImageOut,
)
async def attach_article_image(
    article_id: UUID,
    body: ArticleImageAttachRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    _admin: User = Depends(require_admin),
) -> ArticleImageOut:
    article = await admin_article_service.get_article_by_id(db, article_id)
    if article is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="article_not_found")

    image = await article_image_service.attach_image_to_article(
        db,
        article=article,
        settings=settings,
        object_key=body.object_key,
        public_url=body.public_url,
        caption=body.caption,
        sort_order=body.sort_order,
        is_cover=body.is_cover,
        mime=body.mime,
        width=body.width,
        height=body.height,
        source_url=body.source_url,
        license=body.license,
        imported_at=body.imported_at,
    )
    return ArticleImageOut.model_validate(image)


@router.patch(
    "/{article_id}/images/{image_id}",
    response_model=ArticleImageOut,
)
async def update_article_image(
    article_id: UUID,
    image_id: UUID,
    body: ArticleImageUpdateRequest,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> ArticleImageOut:
    image = await article_image_service.get_image_for_article(
        db,
        article_id=article_id,
        image_id=image_id,
    )
    if image is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="image_not_found")

    image = await article_image_service.update_article_image(
        db,
        image=image,
        caption=body.caption,
        sort_order=body.sort_order,
        is_cover=body.is_cover,
    )
    return ArticleImageOut.model_validate(image)


@router.delete(
    "/{article_id}/images/{image_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_article_image(
    article_id: UUID,
    image_id: UUID,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    _admin: User = Depends(require_admin),
) -> None:
    image = await article_image_service.get_image_for_article(
        db,
        article_id=article_id,
        image_id=image_id,
    )
    if image is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="image_not_found")

    await article_image_service.delete_article_image(db, image=image, settings=settings)
