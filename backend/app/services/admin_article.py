from uuid import UUID



from fastapi import HTTPException, status

from sqlalchemy import delete, func, select

from sqlalchemy.exc import IntegrityError

from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy.orm import selectinload



from app.core.config import Settings

from app.models.article import Article, ArticleStatus

from app.models.article_alias import ArticleAlias

from app.models.article_slug_redirect import ArticleSlugRedirect

from app.schemas.care import CareSummary

from app.schemas.sources import SourceItem
from app.services import search_document as search_document_service





async def get_article_by_id(session: AsyncSession, article_id: UUID) -> Article | None:

    stmt = (

        select(Article)

        .options(
            selectinload(Article.tags),
            selectinload(Article.aliases),
            selectinload(Article.images),
        )

        .where(Article.id == article_id)

    )

    result = await session.execute(stmt)

    return result.scalar_one_or_none()


async def list_articles(
    session: AsyncSession,
    *,
    page: int,
    page_size: int,
    status: ArticleStatus | None = None,
) -> tuple[list[Article], int]:
    filters = []
    if status is not None:
        filters.append(Article.status == status)

    count_stmt = select(func.count()).select_from(Article).where(*filters)
    total = int(await session.scalar(count_stmt) or 0)

    offset = (page - 1) * page_size
    stmt = (
        select(Article)
        .where(*filters)
        .order_by(Article.updated_at.desc(), Article.slug.asc())
        .offset(offset)
        .limit(page_size)
    )
    result = await session.execute(stmt)
    return list(result.scalars().all()), total




def _validate_body(body_zh: str | None, settings: Settings) -> None:

    if body_zh is not None and len(body_zh) > settings.article_body_zh_max_chars:

        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="body_too_long")





def _validate_sources(sources: list[SourceItem] | None, settings: Settings) -> None:

    if sources is not None and len(sources) > settings.article_sources_max_count:

        raise HTTPException(

            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,

            detail="sources_too_many",

        )





async def _sync_aliases(session: AsyncSession, article: Article, aliases: list[str]) -> None:

    cleaned = [a.strip() for a in aliases if a.strip()]

    await session.execute(delete(ArticleAlias).where(ArticleAlias.article_id == article.id))

    for index, alias in enumerate(cleaned):

        session.add(

            ArticleAlias(

                article_id=article.id,

                alias=alias,

                sort_order=index * 10,

            ),

        )





async def _record_slug_redirect(

    session: AsyncSession,

    *,

    article: Article,

    old_slug: str,

    new_slug: str,

) -> None:

    existing = await session.scalar(

        select(ArticleSlugRedirect).where(ArticleSlugRedirect.old_slug == old_slug),

    )

    if existing is None:

        session.add(

            ArticleSlugRedirect(

                old_slug=old_slug,

                article_id=article.id,

                new_slug=new_slug,

            ),

        )





async def create_article(

    session: AsyncSession,

    *,

    slug: str,

    title_zh: str,

    body_zh: str | None,

    status: ArticleStatus,

    settings: Settings,

    summary_zh: str | None = None,

    family_zh: str | None = None,

    genus_zh: str | None = None,

    class_zh: str | None = None,

    order_zh: str | None = None,

    scientific_name: str | None = None,

    care: CareSummary | None = None,

    sources: list[SourceItem] | None = None,

    aliases: list[str] | None = None,

) -> Article:

    _validate_body(body_zh, settings)

    _validate_sources(sources, settings)



    article = Article(

        slug=slug.strip(),

        title_zh=title_zh.strip(),

        body_zh=body_zh,

        status=status,

        summary_zh=summary_zh,

        family_zh=family_zh,

        genus_zh=genus_zh,

        class_zh=class_zh,

        order_zh=order_zh,

        scientific_name=scientific_name,

        care=care.model_dump(exclude_none=True) if care else {},

        sources=[item.model_dump(mode="json") for item in sources] if sources else [],

    )

    session.add(article)

    await session.flush()



    if aliases is not None:

        await _sync_aliases(session, article, aliases)

    await search_document_service.refresh_for_article(session, article)

    try:

        await session.commit()

    except IntegrityError as exc:

        await session.rollback()

        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="slug_conflict") from exc

    await session.refresh(article)

    return await get_article_by_id(session, article.id) or article





async def update_article(

    session: AsyncSession,

    article: Article,

    *,

    slug: str | None,

    title_zh: str | None,

    body_zh: str | None,

    status: ArticleStatus | None,

    settings: Settings,

    summary_zh: str | None = None,

    family_zh: str | None = None,

    genus_zh: str | None = None,

    class_zh: str | None = None,

    order_zh: str | None = None,

    scientific_name: str | None = None,

    care: CareSummary | None = None,

    sources: list[SourceItem] | None = None,

    aliases: list[str] | None = None,

) -> Article:

    if body_zh is not None:

        _validate_body(body_zh, settings)

    if sources is not None:

        _validate_sources(sources, settings)



    if slug is not None:

        new_slug = slug.strip()

        if new_slug != article.slug:

            await _record_slug_redirect(

                session,

                article=article,

                old_slug=article.slug,

                new_slug=new_slug,

            )

            article.slug = new_slug

    if title_zh is not None:

        article.title_zh = title_zh.strip()

    if body_zh is not None:

        article.body_zh = body_zh

    if status is not None:

        article.status = status

    if summary_zh is not None:

        article.summary_zh = summary_zh

    if family_zh is not None:

        article.family_zh = family_zh

    if genus_zh is not None:

        article.genus_zh = genus_zh

    if class_zh is not None:

        article.class_zh = class_zh

    if order_zh is not None:

        article.order_zh = order_zh

    if scientific_name is not None:

        article.scientific_name = scientific_name

    if care is not None:

        article.care = care.model_dump(exclude_none=True)

    if sources is not None:

        article.sources = [item.model_dump(mode="json") for item in sources]

    if aliases is not None:

        await _sync_aliases(session, article, aliases)

    await search_document_service.refresh_for_article(session, article)

    try:

        await session.commit()

    except IntegrityError as exc:

        await session.rollback()

        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="slug_conflict") from exc



    refreshed = await get_article_by_id(session, article.id)

    return refreshed or article





async def offline_article(session: AsyncSession, article: Article) -> Article:

    article.status = ArticleStatus.draft

    await session.commit()

    await session.refresh(article)

    return article


