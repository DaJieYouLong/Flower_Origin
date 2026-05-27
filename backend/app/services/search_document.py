from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.article import Article

_BODY_SNIPPET_MAX = 2000


def build_search_document(
    *,
    title_zh: str,
    summary_zh: str | None,
    scientific_name: str | None,
    family_zh: str | None,
    genus_zh: str | None,
    body_zh: str | None,
    aliases: list[str],
) -> str:
    parts: list[str] = [title_zh.strip()]
    for value in (summary_zh, scientific_name, family_zh, genus_zh):
        if value and value.strip():
            parts.append(value.strip())
    for alias in aliases:
        cleaned = alias.strip()
        if cleaned:
            parts.append(cleaned)
    if body_zh:
        parts.append(body_zh[:_BODY_SNIPPET_MAX].strip())
    return " ".join(parts)


def refresh_search_document(article: Article, aliases: list[str] | None = None) -> None:
    alias_values = aliases
    if alias_values is None:
        alias_values = [item.alias for item in article.aliases]
    article.search_document = build_search_document(
        title_zh=article.title_zh,
        summary_zh=article.summary_zh,
        scientific_name=article.scientific_name,
        family_zh=article.family_zh,
        genus_zh=article.genus_zh,
        body_zh=article.body_zh,
        aliases=alias_values,
    )


async def refresh_for_article_id(session: AsyncSession, article_id: UUID) -> None:
    stmt = (
        select(Article)
        .options(selectinload(Article.aliases))
        .where(Article.id == article_id)
    )
    article = await session.scalar(stmt)
    if article is None:
        return
    refresh_search_document(article)


async def refresh_for_article(session: AsyncSession, article: Article) -> None:
    alias_values = [item.alias for item in article.aliases]
    refresh_search_document(article, alias_values)
