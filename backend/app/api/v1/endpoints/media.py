from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.deps import require_admin
from app.db.session import get_db
from app.models.user import User
from app.schemas.media import MediaUploadResponse
from app.services import article_image as article_image_service

router = APIRouter(prefix="/media", tags=["media"])


@router.post("/upload", status_code=status.HTTP_201_CREATED, response_model=MediaUploadResponse)
async def upload_media(
    file: UploadFile = File(...),
    article_id: UUID | None = Form(default=None),
    context: str | None = Form(default=None),
    settings: Settings = Depends(get_settings),
    _admin: User = Depends(require_admin),
) -> MediaUploadResponse:
    upload_prefix = None
    if context == "home":
        upload_prefix = "home/featured"
    object_key, public_url, mime, checksum = await article_image_service.upload_image(
        settings=settings,
        file=file,
        article_id=article_id,
        upload_prefix=upload_prefix,
    )
    return MediaUploadResponse(
        object_key=object_key,
        public_url=public_url,
        mime=mime,
        checksum=checksum,
    )
