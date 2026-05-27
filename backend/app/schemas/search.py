from pydantic import BaseModel, Field

from app.schemas.article import ArticleSummary, PaginatedResponse


class SearchResultItem(ArticleSummary):
    match_snippet: str | None = Field(
        default=None,
        description="命中摘要片段（搜索页展示，FR-SEARCH-03）",
    )


class SearchResponse(PaginatedResponse[SearchResultItem]):
    suggestions: list[str] = Field(
        default_factory=list,
        description="空 query 或无结果时的引导文案（FR-SEARCH-04）",
    )

    @classmethod
    def build(
        cls,
        items: list[SearchResultItem],
        *,
        page: int,
        page_size: int,
        total: int,
        suggestions: list[str] | None = None,
    ) -> "SearchResponse":
        base = PaginatedResponse.build(items, page=page, page_size=page_size, total=total)
        return cls(
            items=base.items,
            page=base.page,
            page_size=base.page_size,
            total=base.total,
            total_pages=base.total_pages,
            suggestions=suggestions or [],
        )
