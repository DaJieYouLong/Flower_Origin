from __future__ import annotations

from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import Settings
from app.models.article import Article, ArticleStatus
from app.models.home_featured_slot import HomeFeaturedSlot
from app.schemas.home_featured import (
    DEFAULT_COVER_FALLBACK,
    DEFAULT_CTA_LABEL,
    HomeFeaturedSlotAdmin,
    HomeFeaturedSlotPublic,
    HomeFeaturedSlotUpsertItem,
)
from app.services.storage import get_storage_backend


def _strip_or_none(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped if stripped else None


def _article_cover_url(article: Article, settings: Settings) -> str | None:
    storage = get_storage_backend(settings)
    images = sorted(getattr(article, "images", []) or [], key=lambda row: row.sort_order)
    for row in images:
        if row.is_cover and row.public_url:
            return row.public_url.strip()
    for row in images:
        if row.public_url:
            return row.public_url.strip()
        if row.object_key:
            return storage.public_url(row.object_key)
    return None


def _care_whisper(article: Article) -> str | None:
    care = getattr(article, "care", None)
    if not isinstance(care, dict):
        return None
    parts: list[str] = []
    for key in ("light", "temperature_note", "watering", "soil"):
        raw = care.get(key)
        if isinstance(raw, str) and raw.strip():
            parts.append(raw.strip())
    if not parts:
        return None
    return parts[0] if len(parts) == 1 else " · ".join(parts[:2])


def _region_whisper(article: Article) -> str | None:
    care = getattr(article, "care", None)
    if isinstance(care, dict):
        zone = care.get("hardiness_zone")
        if isinstance(zone, str) and zone.strip():
            return zone.strip()
    if article.family_zh and article.family_zh.strip():
        return article.family_zh.strip()
    return None


def resolve_slot_public(
    slot: HomeFeaturedSlot,
    article: Article,
    *,
    settings: Settings,
    include_disabled: bool = False,
) -> HomeFeaturedSlotPublic | None:
    if not include_disabled and not slot.is_enabled:
        return None
    if article.status != ArticleStatus.published:
        return None

    storage = get_storage_backend(settings)
    display_name = _strip_or_none(slot.display_name_zh) or article.title_zh.strip()
    cover_url: str | None = None
    if slot.cover_object_key and slot.cover_object_key.strip():
        cover_url = storage.public_url(slot.cover_object_key.strip())
    if not cover_url:
        cover_url = _article_cover_url(article, settings)

    cover_alt = _strip_or_none(slot.cover_alt_zh) or display_name
    cover_fallback = _strip_or_none(slot.cover_fallback_css) or DEFAULT_COVER_FALLBACK
    cta = _strip_or_none(slot.cta_label_zh) or DEFAULT_CTA_LABEL

    return HomeFeaturedSlotPublic(
        slug=article.slug,
        article_id=article.id,
        sort_order=slot.sort_order,
        display_name_zh=display_name,
        epigraph_zh=_strip_or_none(slot.epigraph_zh),
        floriography_zh=_strip_or_none(slot.floriography_zh)
        or _strip_or_none(article.summary_zh),
        whisper_zh=_strip_or_none(slot.whisper_zh),
        persona_zh=_strip_or_none(slot.persona_zh),
        habit_whisper_zh=_strip_or_none(slot.habit_whisper_zh) or _care_whisper(article),
        region_whisper_zh=_strip_or_none(slot.region_whisper_zh) or _region_whisper(article),
        cta_label_zh=cta,
        cover_url=cover_url,
        cover_alt_zh=cover_alt,
        cover_fallback_css=cover_fallback,
        cover_focal_point=_strip_or_none(slot.cover_focal_point) or "center",
    )


def _slot_to_admin(slot: HomeFeaturedSlot) -> HomeFeaturedSlotAdmin:
    article = slot.article
    return HomeFeaturedSlotAdmin(
        id=slot.id,
        article_id=slot.article_id,
        article_slug=article.slug,
        article_title_zh=article.title_zh,
        article_status=article.status.value,
        sort_order=slot.sort_order,
        is_enabled=slot.is_enabled,
        display_name_zh=slot.display_name_zh,
        epigraph_zh=slot.epigraph_zh,
        floriography_zh=slot.floriography_zh,
        whisper_zh=slot.whisper_zh,
        persona_zh=slot.persona_zh,
        habit_whisper_zh=slot.habit_whisper_zh,
        region_whisper_zh=slot.region_whisper_zh,
        cta_label_zh=slot.cta_label_zh,
        cover_object_key=slot.cover_object_key,
        cover_alt_zh=slot.cover_alt_zh,
        cover_fallback_css=slot.cover_fallback_css,
        cover_focal_point=slot.cover_focal_point,
        created_at=slot.created_at,
        updated_at=slot.updated_at,
    )


async def list_admin_slots(session: AsyncSession) -> list[HomeFeaturedSlotAdmin]:
    stmt = (
        select(HomeFeaturedSlot)
        .options(selectinload(HomeFeaturedSlot.article))
        .order_by(HomeFeaturedSlot.sort_order.asc(), HomeFeaturedSlot.created_at.asc())
    )
    rows = list((await session.execute(stmt)).scalars().all())
    return [_slot_to_admin(row) for row in rows]


async def list_public_slots(session: AsyncSession, *, settings: Settings) -> list[HomeFeaturedSlotPublic]:
    stmt = (
        select(HomeFeaturedSlot)
        .join(Article, HomeFeaturedSlot.article_id == Article.id)
        .options(selectinload(HomeFeaturedSlot.article).selectinload(Article.images))
        .where(
            HomeFeaturedSlot.is_enabled.is_(True),
            Article.status == ArticleStatus.published,
        )
        .order_by(HomeFeaturedSlot.sort_order.asc(), HomeFeaturedSlot.created_at.asc())
    )
    rows = list((await session.execute(stmt)).scalars().all())
    items: list[HomeFeaturedSlotPublic] = []
    for row in rows:
        resolved = resolve_slot_public(row, row.article, settings=settings)
        if resolved is not None:
            items.append(resolved)
    return items


async def _get_articles_map(session: AsyncSession, article_ids: list[UUID]) -> dict[UUID, Article]:
    if not article_ids:
        return {}
    stmt = (
        select(Article)
        .options(selectinload(Article.images))
        .where(Article.id.in_(article_ids))
    )
    rows = list((await session.execute(stmt)).scalars().all())
    return {row.id: row for row in rows}


async def preview_slots(
    session: AsyncSession,
    *,
    settings: Settings,
    items: list[HomeFeaturedSlotUpsertItem],
) -> list[HomeFeaturedSlotPublic]:
    article_ids = [item.article_id for item in items]
    articles = await _get_articles_map(session, article_ids)
    preview: list[HomeFeaturedSlotPublic] = []
    for item in sorted(items, key=lambda row: row.sort_order):
        article = articles.get(item.article_id)
        if article is None:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="article_not_found")
        if article.status != ArticleStatus.published:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="article_not_published",
            )
        if not item.is_enabled:
            continue
        slot = HomeFeaturedSlot(
            id=item.id or UUID(int=0),
            article_id=item.article_id,
            sort_order=item.sort_order,
            is_enabled=item.is_enabled,
            display_name_zh=item.display_name_zh,
            epigraph_zh=item.epigraph_zh,
            floriography_zh=item.floriography_zh,
            whisper_zh=item.whisper_zh,
            persona_zh=item.persona_zh,
            habit_whisper_zh=item.habit_whisper_zh,
            region_whisper_zh=item.region_whisper_zh,
            cta_label_zh=item.cta_label_zh,
            cover_object_key=item.cover_object_key,
            cover_alt_zh=item.cover_alt_zh,
            cover_fallback_css=item.cover_fallback_css,
            cover_focal_point=item.cover_focal_point,
        )
        slot.article = article
        resolved = resolve_slot_public(slot, article, settings=settings, include_disabled=True)
        if resolved is not None:
            preview.append(resolved)
    return preview


async def replace_all_slots(
    session: AsyncSession,
    *,
    items: list[HomeFeaturedSlotUpsertItem],
) -> list[HomeFeaturedSlotAdmin]:
    article_ids = [item.article_id for item in items]
    articles = await _get_articles_map(session, article_ids)
    for item in items:
        article = articles.get(item.article_id)
        if article is None:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="article_not_found")
        if article.status != ArticleStatus.published:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="article_not_published",
            )

    await session.execute(delete(HomeFeaturedSlot))
    new_rows: list[HomeFeaturedSlot] = []
    for item in sorted(items, key=lambda row: row.sort_order):
        row_kwargs = dict(
            article_id=item.article_id,
            sort_order=item.sort_order,
            is_enabled=item.is_enabled,
            display_name_zh=item.display_name_zh,
            epigraph_zh=item.epigraph_zh,
            floriography_zh=item.floriography_zh,
            whisper_zh=item.whisper_zh,
            persona_zh=item.persona_zh,
            habit_whisper_zh=item.habit_whisper_zh,
            region_whisper_zh=item.region_whisper_zh,
            cta_label_zh=item.cta_label_zh,
            cover_object_key=item.cover_object_key,
            cover_alt_zh=item.cover_alt_zh,
            cover_fallback_css=item.cover_fallback_css,
            cover_focal_point=item.cover_focal_point,
        )
        if item.id:
            row = HomeFeaturedSlot(id=item.id, **row_kwargs)
        else:
            row = HomeFeaturedSlot(**row_kwargs)
        session.add(row)
        new_rows.append(row)

    await session.flush()
    for row in new_rows:
        row.article = articles[row.article_id]
    return [_slot_to_admin(row) for row in new_rows]
