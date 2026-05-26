from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.article import ArticleSummary, PaginatedResponse


class FavoriteCreateRequest(BaseModel):
    article_id: UUID


class FavoriteItem(BaseModel):
    favorited_at: datetime
    article: ArticleSummary


FavoriteListResponse = PaginatedResponse[FavoriteItem]


class NoteUpsertRequest(BaseModel):
    content: str = Field(default="", max_length=10_000)


class NotePublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    article_id: UUID
    content: str
    created_at: datetime
    updated_at: datetime


class NoteListItem(BaseModel):
    article_id: UUID
    slug: str
    title_zh: str
    content: str
    updated_at: datetime


NoteListResponse = PaginatedResponse[NoteListItem]
