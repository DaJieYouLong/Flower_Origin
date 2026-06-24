from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.article import PaginatedResponse, TagSummary
from app.schemas.botanical_summary import MorphologySummary, PhenologySummary
from app.services.article_cover import resolve_article_cover_url

__all__ = [
    "AtlasArticleListResponse",
    "AtlasArticleSummary",
    "MorphologySummary",
    "PhenologySummary",
]


class AtlasArticleSummary(BaseModel):
    """图鉴列表项：在 ArticleSummary 基础上附带 phenology / morphology 摘要。"""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    title_zh: str
    summary_zh: str | None = None
    family_zh: str | None = None
    genus_zh: str | None = None
    class_zh: str | None = None
    order_zh: str | None = None
    updated_at: datetime
    tags: list[TagSummary] = Field(default_factory=list)
    phenology: PhenologySummary = Field(default_factory=PhenologySummary)
    morphology: MorphologySummary = Field(default_factory=MorphologySummary)
    cover_url: str | None = None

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
            class_zh=getattr(article, "class_zh", None),
            order_zh=getattr(article, "order_zh", None),
            updated_at=article.updated_at,
            tags=[TagSummary.model_validate(t) for t in article.tags],
            phenology=PhenologySummary.from_storage(phenology_raw),
            morphology=MorphologySummary.from_storage(morphology_raw),
            cover_url=resolve_article_cover_url(article),
        )


AtlasArticleListResponse = PaginatedResponse[AtlasArticleSummary]
