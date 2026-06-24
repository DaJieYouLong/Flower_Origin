from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.article import TagSummary
from app.schemas.botanical_summary import PhenologySummary
from app.services.article_cover import resolve_article_cover_url


class CalendarArticleSummary(BaseModel):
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
    cover_url: str | None = None

    @classmethod
    def from_article(cls, article: Any) -> "CalendarArticleSummary":
        phenology_raw = article.phenology if isinstance(article.phenology, dict) else {}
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
            cover_url=resolve_article_cover_url(article),
        )
