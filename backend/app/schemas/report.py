from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.report import ReportReason, ReportStatus, ReportTargetType


class ReportCreateRequest(BaseModel):
    target_type: ReportTargetType
    target_id: UUID
    reason: ReportReason
    description: str | None = Field(default=None, max_length=2000)


class ReportCreatedResponse(BaseModel):
    id: UUID
    status: ReportStatus


class ReportUpdateRequest(BaseModel):
    status: ReportStatus
    resolution_note: str | None = Field(default=None, max_length=2000)


class AdminReportItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    target_type: ReportTargetType
    target_id: UUID
    reason: ReportReason
    description: str | None = None
    status: ReportStatus
    reporter_email: str | None = None
    created_at: datetime
    resolved_at: datetime | None = None
    resolution_note: str | None = None
