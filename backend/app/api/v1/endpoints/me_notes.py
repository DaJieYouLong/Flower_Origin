from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.article import PaginatedResponse
from app.schemas.personalization import NoteListItem, NotePublic, NoteUpsertRequest
from app.services import article as article_service
from app.services import note as note_service

router = APIRouter(prefix="/me/notes", tags=["me-notes"])


@router.get("", response_model=PaginatedResponse[NoteListItem])
async def list_my_notes(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedResponse[NoteListItem]:
    rows, total = await note_service.list_notes(
        db,
        user_id=current_user.id,
        page=page,
        page_size=page_size,
    )
    items = [
        NoteListItem(
            article_id=note.article_id,
            slug=article.slug,
            title_zh=article.title_zh,
            content=note.content,
            updated_at=note.updated_at,
        )
        for note, article in rows
    ]
    return PaginatedResponse.build(items, page=page, page_size=page_size, total=total)


@router.get("/by-article/{article_id}", response_model=NotePublic)
async def get_my_note_by_article(
    article_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> NotePublic:
    note = await note_service.get_note(db, user_id=current_user.id, article_id=article_id)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="note_not_found")
    return NotePublic.model_validate(note)


@router.put("/by-article/{article_id}", response_model=NotePublic)
async def upsert_my_note_by_article(
    article_id: UUID,
    body: NoteUpsertRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> NotePublic:
    article = await article_service.get_published_article_by_id(db, article_id)
    if article is None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="article_not_published")

    note = await note_service.upsert_note(
        db,
        user_id=current_user.id,
        article=article,
        content=body.content,
    )
    await db.commit()
    await db.refresh(note)
    return NotePublic.model_validate(note)


@router.delete("/by-article/{article_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_my_note_by_article(
    article_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    await note_service.delete_note(db, user_id=current_user.id, article_id=article_id)
    await db.commit()
