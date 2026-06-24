import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.article import Article

DEFAULT_COVER_FALLBACK_CSS = (
    "linear-gradient(165deg, #f6fafc 0%, #eef5f6 42%, #e8f0ec 100%)"
)


class HomeFeaturedSlot(Base):
    __tablename__ = "home_featured_slots"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    article_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("articles.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False)
    is_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    display_name_zh: Mapped[str | None] = mapped_column(String(32), nullable=True)
    epigraph_zh: Mapped[str | None] = mapped_column(String(32), nullable=True)
    floriography_zh: Mapped[str | None] = mapped_column(String(64), nullable=True)
    whisper_zh: Mapped[str | None] = mapped_column(String(140), nullable=True)
    persona_zh: Mapped[str | None] = mapped_column(String(320), nullable=True)
    habit_whisper_zh: Mapped[str | None] = mapped_column(String(80), nullable=True)
    region_whisper_zh: Mapped[str | None] = mapped_column(String(120), nullable=True)
    cta_label_zh: Mapped[str | None] = mapped_column(String(16), nullable=True)
    cover_object_key: Mapped[str | None] = mapped_column(String(512), nullable=True)
    cover_alt_zh: Mapped[str | None] = mapped_column(String(120), nullable=True)
    cover_fallback_css: Mapped[str | None] = mapped_column(String(256), nullable=True)
    cover_focal_point: Mapped[str] = mapped_column(String(32), nullable=False, default="center")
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

    article: Mapped["Article"] = relationship("Article", lazy="joined")
