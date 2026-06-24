from datetime import datetime
from math import ceil
from typing import Any, Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.botanical_summary import MorphologySummary, PhenologySummary
from app.schemas.care import CareSummary
from app.schemas.media import ArticleImageOut
from app.schemas.sources import SourceItem
from app.services.article_cover import resolve_article_cover_url

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    page: int = Field(ge=1)
    page_size: int = Field(ge=1)
    total: int = Field(ge=0)
    total_pages: int = Field(ge=0)

    @classmethod
    def build(cls, items: list[T], *, page: int, page_size: int, total: int) -> "PaginatedResponse[T]":
        total_pages = ceil(total / page_size) if page_size > 0 and total > 0 else 0
        return cls(
            items=items,
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages,
        )


class TagSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slug: str
    name_zh: str


class ArticleSummary(BaseModel):
    """公共条目列表项（browse / search 列表）。"""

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
    cover_url: str | None = Field(
        default=None,
        description="封面图 public_url（派生自 is_cover 图鉴图）",
    )

    @classmethod
    def from_article(cls, article: Any) -> "ArticleSummary":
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
            cover_url=resolve_article_cover_url(article),
        )


class ArticleDetail(BaseModel):
    """公共条目详情 DTO。"""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    title_zh: str = Field(description="中文标题")
    summary_zh: str | None = None
    family_zh: str | None = None
    genus_zh: str | None = None
    class_zh: str | None = None
    order_zh: str | None = None
    scientific_name: str | None = None
    body_zh: str | None = None
    care: CareSummary = Field(default_factory=CareSummary)
    phenology: PhenologySummary = Field(default_factory=PhenologySummary)
    morphology: MorphologySummary = Field(default_factory=MorphologySummary)
    sources: list[SourceItem] = Field(default_factory=list)
    aliases: list[str] = Field(default_factory=list)
    tags: list[TagSummary] = Field(default_factory=list)
    atlas_images: list[ArticleImageOut] = Field(default_factory=list)
    cover_url: str | None = Field(
        default=None,
        description="封面图 public_url（派生自 is_cover 图鉴图）",
    )
    disclaimer_anchor: bool = Field(
        default=True,
        description="条目页展示法务免责提示（REQ-LEGAL-02）",
    )
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_article(cls, article: object, *, disclaimer_anchor: bool = True) -> "ArticleDetail":
        care_raw = getattr(article, "care", None)
        phenology_raw = getattr(article, "phenology", None)
        morphology_raw = getattr(article, "morphology", None)
        sources_raw = getattr(article, "sources", None)
        alias_rows = sorted(
            getattr(article, "aliases", []) or [],
            key=lambda row: getattr(row, "sort_order", 0),
        )
        tag_rows = getattr(article, "tags", []) or []
        image_rows = sorted(
            getattr(article, "images", []) or [],
            key=lambda row: getattr(row, "sort_order", 0),
        )
        cover_url = None
        atlas_images: list[ArticleImageOut] = []
        for row in image_rows:
            item = ArticleImageOut.model_validate(row)
            atlas_images.append(item)
            if item.is_cover and item.public_url:
                cover_url = item.public_url
        if cover_url is None:
            for item in atlas_images:
                if item.public_url:
                    cover_url = item.public_url
                    break
        return cls(
            id=getattr(article, "id"),
            slug=getattr(article, "slug"),
            title_zh=getattr(article, "title_zh"),
            summary_zh=getattr(article, "summary_zh"),
            family_zh=getattr(article, "family_zh"),
            genus_zh=getattr(article, "genus_zh"),
            class_zh=getattr(article, "class_zh", None),
            order_zh=getattr(article, "order_zh", None),
            scientific_name=getattr(article, "scientific_name", None),
            body_zh=getattr(article, "body_zh"),
            care=CareSummary.from_json(care_raw),
            phenology=PhenologySummary.from_storage(
                phenology_raw if isinstance(phenology_raw, dict) else {},
            ),
            morphology=MorphologySummary.from_storage(
                morphology_raw if isinstance(morphology_raw, dict) else {},
            ),
            sources=SourceItem.from_json_list(sources_raw),
            aliases=[row.alias for row in alias_rows],
            tags=[TagSummary.model_validate(tag) for tag in tag_rows],
            atlas_images=atlas_images,
            cover_url=cover_url,
            disclaimer_anchor=disclaimer_anchor,
            created_at=getattr(article, "created_at"),
            updated_at=getattr(article, "updated_at"),
        )
