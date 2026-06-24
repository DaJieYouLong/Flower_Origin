import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, ForeignKey, Integer, String, Table, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

article_tags = Table(
    "article_tags",
    Base.metadata,
    Column("article_id", UUID(as_uuid=True), ForeignKey("articles.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", UUID(as_uuid=True), ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


class ArticleStatus(str, enum.Enum):
    draft = "draft"
    pending_review = "pending_review"
    published = "published"
    rejected = "rejected"


class Article(Base):
    __tablename__ = "articles"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    slug: Mapped[str] = mapped_column(String(200), unique=True, nullable=False, index=True)
    title_zh: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[ArticleStatus] = mapped_column(
        Enum(ArticleStatus, name="article_status", native_enum=False),
        nullable=False,
        default=ArticleStatus.draft,
        index=True,
    )
    body_zh: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary_zh: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    family_zh: Mapped[str | None] = mapped_column(String(200), nullable=True)
    genus_zh: Mapped[str | None] = mapped_column(String(200), nullable=True)
    class_zh: Mapped[str | None] = mapped_column(String(200), nullable=True)
    order_zh: Mapped[str | None] = mapped_column(String(200), nullable=True)
    scientific_name: Mapped[str | None] = mapped_column(String(500), nullable=True, index=True)
    phenology: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default="{}")
    morphology: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default="{}")
    care: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default="{}")
    sources: Mapped[list] = mapped_column(JSONB, nullable=False, server_default="[]")
    search_document: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    tags: Mapped[list["Tag"]] = relationship(
        secondary=article_tags,
        back_populates="articles",
        order_by="Tag.sort_order",
    )
    aliases: Mapped[list["ArticleAlias"]] = relationship(
        back_populates="article",
        order_by="ArticleAlias.sort_order",
        cascade="all, delete-orphan",
    )
    images: Mapped[list["ArticleImage"]] = relationship(
        back_populates="article",
        order_by="ArticleImage.sort_order",
        cascade="all, delete-orphan",
    )


class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    name_zh: Mapped[str] = mapped_column(String(200), nullable=False)
    kind: Mapped[str] = mapped_column(String(32), nullable=False, default="topic")
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    articles: Mapped[list[Article]] = relationship(
        secondary=article_tags,
        back_populates="tags",
    )
