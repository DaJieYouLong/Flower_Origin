from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.deps import require_admin
from app.db.session import get_db
from app.models.article import Article
from app.models.audit_log import AuditLog
from app.models.contribution import Contribution, ContributionState
from app.models.report import Report, ReportStatus
from app.models.user import User
from app.schemas.admin_dashboard import AdminDashboardSummary, AuditLogItem
from app.schemas.article import PaginatedResponse
from app.schemas.contribution import (
    AdminContributionDetail,
    AdminContributionListItem,
    ContributionRejectRequest,
)
from app.schemas.report import AdminReportItem, ReportUpdateRequest
from app.services import contribution as contribution_service
from app.services import report as report_service

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/dashboard/summary", response_model=AdminDashboardSummary)
async def admin_dashboard_summary(
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> AdminDashboardSummary:
    article_count = int(await db.scalar(select(func.count()).select_from(Article)) or 0)
    pending_contributions = int(
        await db.scalar(
            select(func.count())
            .select_from(Contribution)
            .where(Contribution.state == ContributionState.pending_review),
        )
        or 0,
    )
    open_reports = int(
        await db.scalar(
            select(func.count())
            .select_from(Report)
            .where(Report.status.in_([ReportStatus.open, ReportStatus.in_progress])),
        )
        or 0,
    )
    return AdminDashboardSummary(
        article_count=article_count,
        pending_contributions=pending_contributions,
        open_reports=open_reports,
    )


@router.get("/contributions", response_model=PaginatedResponse[AdminContributionListItem])
async def list_admin_contributions(
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
    state: Annotated[ContributionState | None, Query()] = ContributionState.pending_review,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedResponse[AdminContributionListItem]:
    items, total = await contribution_service.list_admin_contributions(
        db,
        state=state,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse.build(items, page=page, page_size=page_size, total=total)


@router.get("/contributions/{contribution_id}", response_model=AdminContributionDetail)
async def get_admin_contribution(
    contribution_id: UUID,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> AdminContributionDetail:
    detail = await contribution_service.get_admin_contribution_detail(db, contribution_id)
    if detail is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="contribution_not_found")
    return detail


@router.post("/contributions/{contribution_id}/approve", response_model=AdminContributionDetail)
async def approve_contribution(
    contribution_id: UUID,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    admin: User = Depends(require_admin),
) -> AdminContributionDetail:
    await contribution_service.approve_contribution(
        db,
        contribution_id=contribution_id,
        reviewer=admin,
        settings=settings,
    )
    detail = await contribution_service.get_admin_contribution_detail(db, contribution_id)
    assert detail is not None
    return detail


@router.post("/contributions/{contribution_id}/reject", response_model=AdminContributionDetail)
async def reject_contribution(
    contribution_id: UUID,
    body: ContributionRejectRequest,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
) -> AdminContributionDetail:
    await contribution_service.reject_contribution(
        db,
        contribution_id=contribution_id,
        reviewer=admin,
        review_note=body.review_note,
    )
    detail = await contribution_service.get_admin_contribution_detail(db, contribution_id)
    assert detail is not None
    return detail


@router.get("/reports", response_model=PaginatedResponse[AdminReportItem])
async def list_admin_reports(
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
    status_filter: Annotated[ReportStatus | None, Query(alias="status")] = ReportStatus.open,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedResponse[AdminReportItem]:
    items, total = await report_service.list_admin_reports(
        db,
        status_filter=status_filter,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse.build(items, page=page, page_size=page_size, total=total)


@router.patch("/reports/{report_id}", response_model=AdminReportItem)
async def update_admin_report(
    report_id: UUID,
    body: ReportUpdateRequest,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin),
) -> AdminReportItem:
    report = await report_service.update_report(
        db,
        report_id=report_id,
        resolver=admin,
        status_value=body.status,
        resolution_note=body.resolution_note,
    )
    reporter = await db.get(User, report.reporter_id) if report.reporter_id else None
    return AdminReportItem(
        id=report.id,
        target_type=report.target_type,
        target_id=report.target_id,
        reason=report.reason,
        description=report.description,
        status=report.status,
        reporter_email=reporter.email if reporter else None,
        created_at=report.created_at,
        resolved_at=report.resolved_at,
        resolution_note=report.resolution_note,
    )


@router.get("/audit-log", response_model=PaginatedResponse[AuditLogItem])
async def list_audit_log(
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 50,
) -> PaginatedResponse[AuditLogItem]:
    total = int(await db.scalar(select(func.count()).select_from(AuditLog)) or 0)
    offset = (page - 1) * page_size
    stmt = (
        select(AuditLog)
        .order_by(AuditLog.occurred_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    items = [AuditLogItem.model_validate(row) for row in result.scalars().all()]
    return PaginatedResponse.build(items, page=page, page_size=page_size, total=total)
