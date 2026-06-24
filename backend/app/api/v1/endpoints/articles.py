from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.deps import require_verified_user
from app.core.limiter import limiter
from app.db.session import get_db
from app.models.user import User
from app.schemas.article import ArticleDetail, ArticleSummary, PaginatedResponse
from app.schemas.contribution import ContributionCreatedResponse, ContributionSubmitRequest
from app.services import article as article_service
from app.services import browse as browse_service
from app.services import contribution as contribution_service

router = APIRouter(prefix="/articles", tags=["articles"])


@router.get(
    "",
    response_model=PaginatedResponse[ArticleSummary],
    deprecated=True,
    summary="[已弃用] 请改用 GET /api/v1/browse/articles",
)
async def list_articles_deprecated(
    db: AsyncSession = Depends(get_db),
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    tag: Annotated[str | None, Query(max_length=100)] = None,
    family: Annotated[str | None, Query(max_length=200)] = None,
    genus: Annotated[str | None, Query(max_length=200)] = None,
) -> PaginatedResponse[ArticleSummary]:
    articles, total = await browse_service.list_browse_articles(
        db,
        page=page,
        page_size=page_size,
        topic=tag,
        family=family,
        genus=genus,
    )
    items = [ArticleSummary.from_article(article) for article in articles]
    return PaginatedResponse.build(items, page=page, page_size=page_size, total=total)


@router.get(
    "/{slug}",
    response_model=ArticleDetail,
    responses={
        301: {
            "description": "旧 slug 永久重定向至当前 slug（FR-ENTRY-02）",
        },
    },
)
async def get_article_by_slug(
    slug: str,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    article = await article_service.get_published_article_by_slug(db, slug)
    if article is not None:
        return ArticleDetail.from_article(
            article,
            disclaimer_anchor=settings.article_disclaimer_enabled,
        )

    redirect = await article_service.get_slug_redirect(db, slug)
    if redirect is not None:
        target = await article_service.get_published_article_by_slug(db, redirect.new_slug)
        if target is not None:
            return RedirectResponse(
                url=f"/api/v1/articles/{redirect.new_slug}",
                status_code=status.HTTP_301_MOVED_PERMANENTLY,
            )

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="article_not_found")


@router.post(
    "/{slug}/contributions",
    status_code=status.HTTP_201_CREATED,
    response_model=ContributionCreatedResponse,
)
@limiter.limit("10/day")
async def submit_article_contribution(
    request: Request,
    slug: str,
    body: ContributionSubmitRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    submitter: User = Depends(require_verified_user),
) -> ContributionCreatedResponse:
    contribution = await contribution_service.submit_contribution(
        db,
        article_slug=slug,
        submitter=submitter,
        snapshot=body.snapshot,
        settings=settings,
    )
    return ContributionCreatedResponse(id=contribution.id, state=contribution.state)
