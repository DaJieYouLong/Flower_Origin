import json
from datetime import UTC, datetime
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import Settings
from app.models.article import Article, ArticleStatus
from app.models.contribution import Contribution, ContributionState
from app.models.user import User
from app.schemas.atlas import MorphologySummary, PhenologySummary
from app.schemas.care import CareSummary
from app.schemas.contribution import (
    AdminContributionDetail,
    AdminContributionListItem,
    ArticleEditableSnapshot,
    ContributionSnapshot,
    MeContributionItem,
)
from app.schemas.sources import SourceItem
from app.services import admin_article as admin_article_service
from app.services import cache_purge as cache_purge_service
from app.services import search_document as search_document_service
from app.services import audit as audit_service
from app.services import article as article_service


def _start_of_utc_day() -> datetime:
    now = datetime.now(UTC)
    return now.replace(hour=0, minute=0, second=0, microsecond=0)


def _validate_snapshot_size(snapshot: ContributionSnapshot, settings: Settings) -> None:
    payload_bytes = len(json.dumps(snapshot.model_dump(mode="json"), ensure_ascii=False).encode("utf-8"))
    if payload_bytes > settings.contribution_payload_max_bytes:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="payload_too_large")


async def _count_user_contributions_today(session: AsyncSession, user_id: UUID) -> int:
    stmt = (
        select(func.count())
        .select_from(Contribution)
        .where(
            Contribution.submitter_id == user_id,
            Contribution.created_at >= _start_of_utc_day(),
        )
    )
    return int(await session.scalar(stmt) or 0)


def article_to_editable_snapshot(article: Article) -> ArticleEditableSnapshot:
    alias_rows = sorted(article.aliases or [], key=lambda row: row.sort_order)
    return ArticleEditableSnapshot(
        title_zh=article.title_zh,
        summary_zh=article.summary_zh,
        family_zh=article.family_zh,
        genus_zh=article.genus_zh,
        scientific_name=article.scientific_name,
        body_zh=article.body_zh,
        aliases=[row.alias for row in alias_rows],
        care=CareSummary.from_json(article.care),
        phenology=PhenologySummary.from_storage(article.phenology if isinstance(article.phenology, dict) else {}),
        morphology=MorphologySummary.from_storage(article.morphology if isinstance(article.morphology, dict) else {}),
        sources=SourceItem.from_json_list(article.sources),
    )


async def submit_contribution(
    session: AsyncSession,
    *,
    article_slug: str,
    submitter: User,
    snapshot: ContributionSnapshot,
    settings: Settings,
) -> Contribution:
    if not submitter.email_verified:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="email_not_verified")

    _validate_snapshot_size(snapshot, settings)

    if await _count_user_contributions_today(session, submitter.id) >= settings.contribution_daily_limit:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="contribution_quota_exceeded")

    article = await article_service.get_published_article_by_slug(session, article_slug)
    if article is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="article_not_found")

    if snapshot.body_zh is not None and len(snapshot.body_zh) > settings.article_body_zh_max_chars:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="body_too_long")
    if snapshot.sources is not None and len(snapshot.sources) > settings.article_sources_max_count:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="sources_too_many")

    contribution = Contribution(
        article_id=article.id,
        submitter_id=submitter.id,
        payload=snapshot.model_dump(mode="json", exclude_none=True),
        state=ContributionState.pending_review,
    )
    session.add(contribution)
    await session.commit()
    await session.refresh(contribution)
    return contribution


async def list_my_contributions(
    session: AsyncSession,
    *,
    user_id: UUID,
    page: int,
    page_size: int,
) -> tuple[list[MeContributionItem], int]:
    count_stmt = select(func.count()).select_from(Contribution).where(Contribution.submitter_id == user_id)
    total = int(await session.scalar(count_stmt) or 0)

    offset = (page - 1) * page_size
    stmt = (
        select(Contribution, Article)
        .join(Article, Contribution.article_id == Article.id)
        .where(Contribution.submitter_id == user_id)
        .order_by(Contribution.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    result = await session.execute(stmt)
    items = [
        MeContributionItem(
            id=contribution.id,
            article_slug=article.slug,
            article_title_zh=article.title_zh,
            state=contribution.state,
            reject_reason=contribution.review_note if contribution.state == ContributionState.rejected else None,
            created_at=contribution.created_at,
            reviewed_at=contribution.reviewed_at,
        )
        for contribution, article in result.all()
    ]
    return items, total


async def list_admin_contributions(
    session: AsyncSession,
    *,
    state: ContributionState | None,
    page: int,
    page_size: int,
) -> tuple[list[AdminContributionListItem], int]:
    filters = []
    if state is not None:
        filters.append(Contribution.state == state)

    count_stmt = select(func.count()).select_from(Contribution).where(*filters)
    total = int(await session.scalar(count_stmt) or 0)

    offset = (page - 1) * page_size
    stmt = (
        select(Contribution, Article, User)
        .join(Article, Contribution.article_id == Article.id)
        .outerjoin(User, Contribution.submitter_id == User.id)
        .where(*filters)
        .order_by(Contribution.created_at.asc())
        .offset(offset)
        .limit(page_size)
    )
    result = await session.execute(stmt)
    items = [
        AdminContributionListItem(
            id=contribution.id,
            article_slug=article.slug,
            article_title_zh=article.title_zh,
            submitter_email=user.email if user is not None else "(已注销)",
            state=contribution.state,
            created_at=contribution.created_at,
        )
        for contribution, article, user in result.all()
    ]
    return items, total


async def get_admin_contribution_detail(
    session: AsyncSession,
    contribution_id: UUID,
) -> AdminContributionDetail | None:
    stmt = (
        select(Contribution)
        .options(
            selectinload(Contribution.article).selectinload(Article.aliases),
            selectinload(Contribution.submitter),
        )
        .where(Contribution.id == contribution_id)
    )
    contribution = await session.scalar(stmt)
    if contribution is None:
        return None

    return AdminContributionDetail(
        id=contribution.id,
        state=contribution.state,
        article_slug=contribution.article.slug,
        article_title_zh=contribution.article.title_zh,
        submitter_email=contribution.submitter.email if contribution.submitter is not None else "(已注销)",
        payload=contribution.payload,
        current=article_to_editable_snapshot(contribution.article),
        created_at=contribution.created_at,
        reviewed_at=contribution.reviewed_at,
        review_note=contribution.review_note,
    )


async def _get_contribution_for_review(
    session: AsyncSession,
    contribution_id: UUID,
) -> Contribution | None:
    stmt = (
        select(Contribution)
        .options(
            selectinload(Contribution.article).selectinload(Article.aliases),
        )
        .where(Contribution.id == contribution_id)
    )
    return await session.scalar(stmt)


async def _apply_snapshot_to_article(
    session: AsyncSession,
    article: Article,
    payload: dict,
    settings: Settings,
) -> None:
    snapshot = ContributionSnapshot.model_validate(payload)

    if snapshot.title_zh is not None:
        article.title_zh = snapshot.title_zh.strip()
    if snapshot.summary_zh is not None:
        article.summary_zh = snapshot.summary_zh
    if snapshot.family_zh is not None:
        article.family_zh = snapshot.family_zh
    if snapshot.genus_zh is not None:
        article.genus_zh = snapshot.genus_zh
    if snapshot.scientific_name is not None:
        article.scientific_name = snapshot.scientific_name
    if snapshot.body_zh is not None:
        if len(snapshot.body_zh) > settings.article_body_zh_max_chars:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="body_too_long")
        article.body_zh = snapshot.body_zh
    if snapshot.care is not None:
        article.care = snapshot.care.model_dump(exclude_none=True)
    if snapshot.phenology is not None:
        article.phenology = snapshot.phenology.model_dump(exclude_none=True)
    if snapshot.morphology is not None:
        article.morphology = snapshot.morphology.model_dump(exclude_none=True)
    if snapshot.sources is not None:
        if len(snapshot.sources) > settings.article_sources_max_count:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="sources_too_many")
        article.sources = [item.model_dump(mode="json") for item in snapshot.sources]
    if snapshot.aliases is not None:
        await admin_article_service._sync_aliases(session, article, snapshot.aliases)


async def approve_contribution(
    session: AsyncSession,
    *,
    contribution_id: UUID,
    reviewer: User,
    settings: Settings,
) -> Contribution:
    contribution = await _get_contribution_for_review(session, contribution_id)
    if contribution is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="contribution_not_found")
    if contribution.state != ContributionState.pending_review:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="contribution_not_pending")

    before = article_to_editable_snapshot(contribution.article).model_dump(mode="json")
    await _apply_snapshot_to_article(session, contribution.article, contribution.payload, settings)
    await search_document_service.refresh_for_article(session, contribution.article)

    contribution.state = ContributionState.approved
    contribution.reviewer_id = reviewer.id
    contribution.reviewed_at = datetime.now(UTC)
    contribution.review_note = None

    after = article_to_editable_snapshot(contribution.article).model_dump(mode="json")
    await audit_service.append_audit_log(
        session,
        actor_id=reviewer.id,
        action="contribution.approve",
        target_type="contribution",
        target_id=contribution.id,
        payload={
            "article_id": str(contribution.article_id),
            "before": before,
            "after": after,
        },
    )

    await session.commit()
    await session.refresh(contribution)

    if contribution.article.status == ArticleStatus.published:
        await cache_purge_service.maybe_purge_article(
            settings=settings,
            slug=contribution.article.slug,
            article_id=contribution.article_id,
        )

    return contribution


async def reject_contribution(
    session: AsyncSession,
    *,
    contribution_id: UUID,
    reviewer: User,
    review_note: str,
) -> Contribution:
    contribution = await _get_contribution_for_review(session, contribution_id)
    if contribution is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="contribution_not_found")
    if contribution.state != ContributionState.pending_review:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="contribution_not_pending")

    contribution.state = ContributionState.rejected
    contribution.reviewer_id = reviewer.id
    contribution.reviewed_at = datetime.now(UTC)
    contribution.review_note = review_note.strip()

    await audit_service.append_audit_log(
        session,
        actor_id=reviewer.id,
        action="contribution.reject",
        target_type="contribution",
        target_id=contribution.id,
        payload={
            "article_id": str(contribution.article_id),
            "review_note": contribution.review_note,
        },
    )

    await session.commit()
    await session.refresh(contribution)
    return contribution
