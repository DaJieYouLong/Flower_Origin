from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.article import PaginatedResponse
from app.schemas.personalization import FavoriteCreateRequest, FavoriteItem
from app.services import article as article_service
from app.services import favorite as favorite_service

router = APIRouter(prefix="/me/favorites", tags=["me-favorites"])


@router.get("", response_model=PaginatedResponse[FavoriteItem])
async def list_my_favorites(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedResponse[FavoriteItem]:
    rows, total = await favorite_service.list_favorites(
        db,
        user_id=current_user.id,
        page=page,
        page_size=page_size,
    )
    items = [FavoriteItem.model_validate(favorite_service.favorite_item_from_row(fav, art)) for fav, art in rows]
    return PaginatedResponse.build(items, page=page, page_size=page_size, total=total)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=FavoriteItem)
async def add_my_favorite(
    body: FavoriteCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FavoriteItem:
    article = await article_service.get_published_article_by_id(db, body.article_id)
    if article is None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="article_not_published")

    existing = await favorite_service.get_favorite(
        db,
        user_id=current_user.id,
        article_id=body.article_id,
    )
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="already_favorited")

    favorite = await favorite_service.add_favorite(db, user_id=current_user.id, article=article)
    await db.commit()
    await db.refresh(favorite)
    return FavoriteItem.model_validate(favorite_service.favorite_item_from_row(favorite, article))


@router.delete("/{article_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_my_favorite(
    article_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    await favorite_service.remove_favorite(db, user_id=current_user.id, article_id=article_id)
    await db.commit()
