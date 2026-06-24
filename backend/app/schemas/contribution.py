from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.contribution import ContributionState
from app.schemas.botanical_summary import MorphologySummary, PhenologySummary
from app.schemas.care import CareSummary
from app.schemas.sources import SourceItem


class ContributionSnapshot(BaseModel):
    """UGC 快照：与 Admin PATCH 可编辑子集同构（docs/数据模型 §3.6.5）。"""

    title_zh: str | None = Field(default=None, max_length=500)
    summary_zh: str | None = Field(default=None, max_length=1000)
    family_zh: str | None = Field(default=None, max_length=200)
    genus_zh: str | None = Field(default=None, max_length=200)
    scientific_name: str | None = Field(default=None, max_length=500)
    body_zh: str | None = None
    aliases: list[str] | None = None
    care: CareSummary | None = None
    phenology: PhenologySummary | None = None
    morphology: MorphologySummary | None = None
    sources: list[SourceItem] | None = None

    @model_validator(mode="after")
    def at_least_one_field(self) -> "ContributionSnapshot":
        if not self.model_dump(exclude_none=True):
            raise ValueError("snapshot_empty")
        return self


class ContributionSubmitRequest(BaseModel):
    snapshot: ContributionSnapshot


class ContributionCreatedResponse(BaseModel):
    id: UUID
    state: ContributionState


class MeContributionItem(BaseModel):
    id: UUID
    article_slug: str
    article_title_zh: str
    state: ContributionState
    reject_reason: str | None = None
    created_at: datetime
    reviewed_at: datetime | None = None


class ArticleEditableSnapshot(BaseModel):
    title_zh: str
    summary_zh: str | None = None
    family_zh: str | None = None
    genus_zh: str | None = None
    scientific_name: str | None = None
    body_zh: str | None = None
    aliases: list[str] = Field(default_factory=list)
    care: CareSummary = Field(default_factory=CareSummary)
    phenology: PhenologySummary = Field(default_factory=PhenologySummary)
    morphology: MorphologySummary = Field(default_factory=MorphologySummary)
    sources: list[SourceItem] = Field(default_factory=list)


class AdminContributionListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    article_slug: str
    article_title_zh: str
    submitter_email: str
    state: ContributionState
    created_at: datetime


class AdminContributionDetail(BaseModel):
    id: UUID
    state: ContributionState
    article_slug: str
    article_title_zh: str
    submitter_email: str
    payload: dict[str, Any]
    current: ArticleEditableSnapshot
    created_at: datetime
    reviewed_at: datetime | None = None
    review_note: str | None = None


class ContributionRejectRequest(BaseModel):
    review_note: str = Field(min_length=1, max_length=2000)
