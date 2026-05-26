from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.deps import get_current_user, require_verified_user
from app.core.limiter import limiter
from app.db.session import get_db
from app.models.contribution import ContributionState
from app.models.user import User
from app.schemas.article import PaginatedResponse
from app.schemas.contribution import (
    ContributionCreatedResponse,
    ContributionSubmitRequest,
    MeContributionItem,
)
from app.services import contribution as contribution_service

router = APIRouter(prefix="/me/contributions", tags=["me-contributions"])


@router.get("", response_model=PaginatedResponse[MeContributionItem])
async def list_my_contributions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedResponse[MeContributionItem]:
    items, total = await contribution_service.list_my_contributions(
        db,
        user_id=current_user.id,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse.build(items, page=page, page_size=page_size, total=total)
