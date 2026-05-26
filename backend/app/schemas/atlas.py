from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.article import PaginatedResponse, TagSummary


class PhenologySummary(BaseModel):
    bloom_month_start: int | None = None
    bloom_month_end: int | None = None
    bloom_season_tags: list[str] = Field(default_factory=list)


class MorphologySummary(BaseModel):
    plant_habit: str | None = None
    leaf_phylotaxy: str | None = None
    leaf_shape_simple: str | None = None
    inflorescence_type: str | None = None
    flower_symmetry: str | None = None
    flower_colors: list[str] = Field(default_factory=list)


class AtlasArticleSummary(BaseModel):
    """图鉴列表项：在 ArticleSummary 基础上附带 phenology / morphology 摘要。"""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    title_zh: str
    summary_zh: str | None = None
    family_zh: str | None = None
    genus_zh: str | None = None
    updated_at: datetime
    tags: list[TagSummary] = Field(default_factory=list)
    phenology: PhenologySummary = Field(default_factory=PhenologySummary)
    morphology: MorphologySummary = Field(default_factory=MorphologySummary)

    @classmethod
    def from_article(cls, article: Any) -> "AtlasArticleSummary":
        phenology_raw = article.phenology if isinstance(article.phenology, dict) else {}
        morphology_raw = article.morphology if isinstance(article.morphology, dict) else {}
        return cls(
            id=article.id,
            slug=article.slug,
            title_zh=article.title_zh,
            summary_zh=article.summary_zh,
            family_zh=article.family_zh,
            genus_zh=article.genus_zh,
            updated_at=article.updated_at,
            tags=[TagSummary.model_validate(t) for t in article.tags],
            phenology=PhenologySummary.model_validate(phenology_raw),
            morphology=MorphologySummary.model_validate(morphology_raw),
        )


AtlasArticleListResponse = PaginatedResponse[AtlasArticleSummary]
