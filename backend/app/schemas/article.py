from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ArticleDetail(BaseModel):
    """公共条目详情 DTO（M0 最小字段；后续扩展 care / sources / atlas 等）。"""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    title_zh: str = Field(description="中文标题")
    body_zh: str | None = None
    created_at: datetime
    updated_at: datetime
