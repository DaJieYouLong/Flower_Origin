from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AdminDashboardSummary(BaseModel):
    article_count: int
    pending_contributions: int
    open_reports: int


class AuditLogItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    actor_id: UUID | None
    action: str
    target_type: str
    target_id: UUID
    payload: dict[str, Any]
    occurred_at: datetime
