from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

DEFAULT_CTA_LABEL = "阅读条目"
DEFAULT_COVER_FALLBACK = (
    "linear-gradient(165deg, #f6fafc 0%, #eef5f6 42%, #e8f0ec 100%)"
)


class HomeFeaturedSlotUpsertItem(BaseModel):
    """Admin PUT /admin/home/featured 单项。"""

    id: UUID | None = None
    article_id: UUID
    sort_order: int = Field(ge=0)
    is_enabled: bool = True
    display_name_zh: str | None = Field(default=None, max_length=32)
    epigraph_zh: str | None = Field(default=None, max_length=32)
    floriography_zh: str | None = Field(default=None, max_length=64)
    whisper_zh: str | None = Field(default=None, max_length=140)
    persona_zh: str | None = Field(default=None, max_length=320)
    habit_whisper_zh: str | None = Field(default=None, max_length=80)
    region_whisper_zh: str | None = Field(default=None, max_length=120)
    cta_label_zh: str | None = Field(default=None, max_length=16)
    cover_object_key: str | None = Field(default=None, max_length=512)
    cover_alt_zh: str | None = Field(default=None, max_length=120)
    cover_fallback_css: str | None = Field(default=None, max_length=256)
    cover_focal_point: str = Field(default="center", max_length=32)


class HomeFeaturedReplaceRequest(BaseModel):
    slots: list[HomeFeaturedSlotUpsertItem] = Field(default_factory=list)


class HomeFeaturedPreviewRequest(BaseModel):
    slots: list[HomeFeaturedSlotUpsertItem] = Field(default_factory=list)


class HomeFeaturedSlotAdmin(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    article_id: UUID
    article_slug: str
    article_title_zh: str
    article_status: str
    sort_order: int
    is_enabled: bool
    display_name_zh: str | None = None
    epigraph_zh: str | None = None
    floriography_zh: str | None = None
    whisper_zh: str | None = None
    persona_zh: str | None = None
    habit_whisper_zh: str | None = None
    region_whisper_zh: str | None = None
    cta_label_zh: str | None = None
    cover_object_key: str | None = None
    cover_alt_zh: str | None = None
    cover_fallback_css: str | None = None
    cover_focal_point: str = "center"
    created_at: datetime
    updated_at: datetime


class HomeFeaturedAdminListResponse(BaseModel):
    items: list[HomeFeaturedSlotAdmin] = Field(default_factory=list)


class HomeFeaturedSlotPublic(BaseModel):
    """访客首页全屏章节 DTO（字段已 resolve）。"""

    slug: str
    article_id: UUID
    sort_order: int
    display_name_zh: str
    epigraph_zh: str | None = None
    floriography_zh: str | None = None
    whisper_zh: str | None = None
    persona_zh: str | None = None
    habit_whisper_zh: str | None = None
    region_whisper_zh: str | None = None
    cta_label_zh: str = DEFAULT_CTA_LABEL
    cover_url: str | None = None
    cover_alt_zh: str
    cover_fallback_css: str = DEFAULT_COVER_FALLBACK
    cover_focal_point: str = "center"


class HomeFeaturedPublicResponse(BaseModel):
    items: list[HomeFeaturedSlotPublic] = Field(default_factory=list)
