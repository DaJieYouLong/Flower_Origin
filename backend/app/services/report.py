from datetime import UTC, datetime
from uuid import UUID

from fastapi import HTTPException, Request, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.models.article import Article, ArticleStatus
from app.models.personalization import Note
from app.models.report import Report, ReportStatus, ReportTargetType
from app.models.user import User
from app.schemas.report import AdminReportItem
from app.services import audit as audit_service


def _start_of_utc_day() -> datetime:
    now = datetime.now(UTC)
    return now.replace(hour=0, minute=0, second=0, microsecond=0)


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client:
        return request.client.host
    return "unknown"


async def _count_reports_today_by_ip(session: AsyncSession, ip: str) -> int:
    # V1：按 reporter_id 为空 + description 前缀存 IP 过重；简化为全局 IP 限流由 slowapi 兜底，
    # 此处仅统计当日全站举报总量作为软限（开发期可接受）。
    _ = ip
    stmt = select(func.count()).select_from(Report).where(Report.created_at >= _start_of_utc_day())
    return int(await session.scalar(stmt) or 0)


async def _validate_target(session: AsyncSession, target_type: ReportTargetType, target_id: UUID) -> None:
    if target_type == ReportTargetType.article:
        stmt = select(Article.id).where(
            Article.id == target_id,
            Article.status == ArticleStatus.published,
        )
        if await session.scalar(stmt) is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="target_not_found")
        return

    if target_type == ReportTargetType.note:
        stmt = select(Note.id).where(Note.id == target_id)
        if await session.scalar(stmt) is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="target_not_found")
        return

    raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="invalid_target_type")


async def create_report(
    session: AsyncSession,
    *,
    request: Request,
    target_type: ReportTargetType,
    target_id: UUID,
    reason,
    description: str | None,
    reporter: User | None,
    settings: Settings,
) -> Report:
    if description is not None and len(description) > settings.report_description_max_chars:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="description_too_long")

    ip = _client_ip(request)
    if await _count_reports_today_by_ip(session, ip) >= settings.reports_daily_limit:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="report_quota_exceeded")

    await _validate_target(session, target_type, target_id)

    report = Report(
        target_type=target_type,
        target_id=target_id,
        reporter_id=reporter.id if reporter else None,
        reason=reason,
        description=description,
        status=ReportStatus.open,
    )
    session.add(report)
    await session.commit()
    await session.refresh(report)
    return report


async def list_admin_reports(
    session: AsyncSession,
    *,
    status_filter: ReportStatus | None,
    page: int,
    page_size: int,
) -> tuple[list[AdminReportItem], int]:
    filters = []
    if status_filter is not None:
        filters.append(Report.status == status_filter)

    count_stmt = select(func.count()).select_from(Report).where(*filters)
    total = int(await session.scalar(count_stmt) or 0)

    offset = (page - 1) * page_size
    stmt = (
        select(Report, User)
        .outerjoin(User, Report.reporter_id == User.id)
        .where(*filters)
        .order_by(Report.created_at.asc())
        .offset(offset)
        .limit(page_size)
    )
    result = await session.execute(stmt)
    items = [
        AdminReportItem(
            id=report.id,
            target_type=report.target_type,
            target_id=report.target_id,
            reason=report.reason,
            description=report.description,
            status=report.status,
            reporter_email=user.email if user else None,
            created_at=report.created_at,
            resolved_at=report.resolved_at,
            resolution_note=report.resolution_note,
        )
        for report, user in result.all()
    ]
    return items, total


async def update_report(
    session: AsyncSession,
    *,
    report_id: UUID,
    resolver: User,
    status_value: ReportStatus,
    resolution_note: str | None,
) -> Report:
    report = await session.get(Report, report_id)
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="report_not_found")

    previous_status = report.status
    report.status = status_value
    report.resolver_id = resolver.id
    report.resolution_note = resolution_note

    if status_value == ReportStatus.closed and report.resolved_at is None:
        report.resolved_at = datetime.now(UTC)

    if status_value == ReportStatus.closed and previous_status != ReportStatus.closed:
        await audit_service.append_audit_log(
            session,
            actor_id=resolver.id,
            action="report.close",
            target_type="report",
            target_id=report.id,
            payload={
                "target_type": report.target_type.value,
                "target_id": str(report.target_id),
                "resolution_note": resolution_note,
            },
        )

    await session.commit()
    await session.refresh(report)
    return report
