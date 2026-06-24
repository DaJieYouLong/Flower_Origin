from datetime import datetime

from uuid import UUID



from pydantic import BaseModel, ConfigDict, Field



from app.models.article import ArticleStatus

from app.schemas.care import CareSummary

from app.schemas.sources import SourceItem





class ArticleAdminDetail(BaseModel):

    model_config = ConfigDict(from_attributes=True)



    id: UUID

    slug: str

    title_zh: str

    status: ArticleStatus

    body_zh: str | None = None

    summary_zh: str | None = None

    family_zh: str | None = None

    genus_zh: str | None = None

    class_zh: str | None = None

    order_zh: str | None = None

    scientific_name: str | None = None

    care: CareSummary = Field(default_factory=CareSummary)

    sources: list[SourceItem] = Field(default_factory=list)

    aliases: list[str] = Field(default_factory=list)

    created_at: datetime

    updated_at: datetime



    @classmethod

    def from_article(cls, article: object) -> "ArticleAdminDetail":

        from app.schemas.article import ArticleDetail



        detail = ArticleDetail.from_article(article)

        return cls(

            id=detail.id,

            slug=detail.slug,

            title_zh=detail.title_zh,

            status=getattr(article, "status"),

            body_zh=detail.body_zh,

            summary_zh=detail.summary_zh,

            family_zh=detail.family_zh,

            genus_zh=detail.genus_zh,

            class_zh=detail.class_zh,

            order_zh=detail.order_zh,

            scientific_name=detail.scientific_name,

            care=detail.care,

            sources=detail.sources,

            aliases=detail.aliases,

            created_at=detail.created_at,

            updated_at=detail.updated_at,

        )





class ArticleCreateRequest(BaseModel):

    slug: str = Field(min_length=1, max_length=200)

    title_zh: str = Field(min_length=1, max_length=500)

    body_zh: str | None = None

    status: ArticleStatus = ArticleStatus.draft

    summary_zh: str | None = Field(default=None, max_length=1000)

    family_zh: str | None = Field(default=None, max_length=200)

    genus_zh: str | None = Field(default=None, max_length=200)

    class_zh: str | None = Field(default=None, max_length=200)

    order_zh: str | None = Field(default=None, max_length=200)

    scientific_name: str | None = Field(default=None, max_length=500)

    care: CareSummary | None = None

    sources: list[SourceItem] | None = None

    aliases: list[str] | None = None





class ArticleUpdateRequest(BaseModel):

    slug: str | None = Field(default=None, min_length=1, max_length=200)

    title_zh: str | None = Field(default=None, min_length=1, max_length=500)

    body_zh: str | None = None

    status: ArticleStatus | None = None

    summary_zh: str | None = Field(default=None, max_length=1000)

    family_zh: str | None = Field(default=None, max_length=200)

    genus_zh: str | None = Field(default=None, max_length=200)

    class_zh: str | None = Field(default=None, max_length=200)

    order_zh: str | None = Field(default=None, max_length=200)

    scientific_name: str | None = Field(default=None, max_length=500)

    care: CareSummary | None = None

    sources: list[SourceItem] | None = None

    aliases: list[str] | None = None


class ArticleAdminListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    title_zh: str
    status: ArticleStatus
    updated_at: datetime


class PurgeArticleRequest(BaseModel):
    slug: str | None = Field(default=None, min_length=1, max_length=200)
    article_id: UUID | None = None


class PurgeArticleResponse(BaseModel):
    status: str
    message: str
    slug: str | None = None
    article_id: UUID | None = None

