from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.deps import get_optional_user
from app.core.limiter import limiter
from app.db.session import get_db
from app.models.user import User
from app.schemas.report import ReportCreateRequest, ReportCreatedResponse
from app.services import report as report_service

router = APIRouter(prefix="/reports", tags=["reports"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ReportCreatedResponse)
@limiter.limit("20/day")
async def create_report(
    request: Request,
    body: ReportCreateRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    reporter: User | None = Depends(get_optional_user),
) -> ReportCreatedResponse:
    report = await report_service.create_report(
        db,
        request=request,
        target_type=body.target_type,
        target_id=body.target_id,
        reason=body.reason,
        description=body.description,
        reporter=reporter,
        settings=settings,
    )
    return ReportCreatedResponse(id=report.id, status=report.status)
