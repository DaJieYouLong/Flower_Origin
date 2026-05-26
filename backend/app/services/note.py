from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.article import Article
from app.models.personalization import Note


def sanitize_note_content(raw: str) -> str:
    return raw.replace("\x00", "").strip()


async def list_notes(
    session: AsyncSession,
    *,
    user_id: UUID,
    page: int,
    page_size: int,
) -> tuple[list[tuple[Note, Article]], int]:
    filters = [Note.user_id == user_id]

    count_stmt = select(func.count(Note.article_id)).where(*filters)
    total = int(await session.scalar(count_stmt) or 0)

    offset = (page - 1) * page_size
    stmt = (
        select(Note, Article)
        .join(Article, Note.article_id == Article.id)
        .where(*filters)
        .order_by(Note.updated_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    result = await session.execute(stmt)
    return list(result.all()), total


async def get_note(
    session: AsyncSession,
    *,
    user_id: UUID,
    article_id: UUID,
) -> Note | None:
    stmt = select(Note).where(Note.user_id == user_id, Note.article_id == article_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def upsert_note(
    session: AsyncSession,
    *,
    user_id: UUID,
    article: Article,
    content: str,
) -> Note:
    note = await get_note(session, user_id=user_id, article_id=article.id)
    cleaned = sanitize_note_content(content)
    if note is None:
        note = Note(user_id=user_id, article_id=article.id, content=cleaned)
        session.add(note)
    else:
        note.content = cleaned
    await session.flush()
    return note


async def delete_note(session: AsyncSession, *, user_id: UUID, article_id: UUID) -> None:
    note = await get_note(session, user_id=user_id, article_id=article_id)
    if note is not None:
        await session.delete(note)
