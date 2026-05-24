from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.article import ArticleDetail
from app.services import article as article_service

router = APIRouter(prefix="/articles", tags=["articles"])


@router.get("/{slug}", response_model=ArticleDetail)
async def get_article_by_slug(
    slug: str,
    db: AsyncSession = Depends(get_db),
) -> ArticleDetail:
    article = await article_service.get_published_article_by_slug(db, slug)
    if article is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="article_not_found")
    return ArticleDetail.model_validate(article)
