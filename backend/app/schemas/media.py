from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ArticleImageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    object_key: str
    public_url: str | None = None
    caption: str | None = None
    sort_order: int = 0
    is_cover: bool = False
    mime: str
    width: int | None = None
    height: int | None = None
    source_url: str | None = None
    license: str | None = None


class MediaUploadResponse(BaseModel):
    object_key: str
    public_url: str
    mime: str
    width: int | None = None
    height: int | None = None
    checksum: str | None = None


class ArticleImageAttachRequest(BaseModel):
    object_key: str = Field(min_length=1, max_length=512)
    public_url: str | None = Field(default=None, max_length=2048)
    caption: str | None = Field(default=None, max_length=500)
    sort_order: int | None = Field(default=None, ge=0)
    is_cover: bool = False
    mime: str = Field(min_length=1, max_length=64)
    width: int | None = Field(default=None, ge=1)
    height: int | None = Field(default=None, ge=1)
    source_url: str | None = Field(default=None, max_length=2048)
    license: str | None = Field(default=None, max_length=128)
    imported_at: datetime | None = None


class ArticleImageUpdateRequest(BaseModel):
    caption: str | None = Field(default=None, max_length=500)
    sort_order: int | None = Field(default=None, ge=0)
    is_cover: bool | None = None
