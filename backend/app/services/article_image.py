import hashlib
import uuid
from pathlib import PurePosixPath
from uuid import UUID

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.models.article import Article
from app.models.article_image import ArticleImage
from app.services.storage import StorageBackend, get_storage_backend


def _mime_from_bytes(data: bytes, fallback: str | None) -> str | None:
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return fallback


def _extension_for_mime(mime: str) -> str:
    mapping = {
        "image/jpeg": "jpg",
        "image/png": "png",
        "image/webp": "webp",
    }
    ext = mapping.get(mime)
    if ext is None:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="unsupported_mime")
    return ext


async def upload_image(
    *,
    settings: Settings,
    file: UploadFile,
    article_id: UUID | None = None,
    upload_prefix: str | None = None,
) -> tuple[str, str, str, str | None]:
    data = await file.read()
    if not data:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="empty_file")
    if len(data) > settings.article_image_max_bytes:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="file_too_large")

    mime = _mime_from_bytes(data, file.content_type)
    if mime is None or mime not in settings.allowed_image_mimes:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="unsupported_mime")

    ext = _extension_for_mime(mime)
    image_id = uuid.uuid4()
    if upload_prefix:
        prefix = upload_prefix.strip().strip("/")
    elif article_id:
        prefix = f"articles/{article_id}"
    else:
        prefix = "uploads"
    object_key = str(PurePosixPath(prefix) / f"{image_id}.{ext}")

    storage = get_storage_backend(settings)
    await storage.put(object_key, data, mime)
    public_url = storage.public_url(object_key)
    checksum = hashlib.sha256(data).hexdigest()
    return object_key, public_url, mime, checksum


async def count_article_images(session: AsyncSession, article_id: UUID) -> int:
    stmt = select(func.count()).select_from(ArticleImage).where(ArticleImage.article_id == article_id)
    return int(await session.scalar(stmt) or 0)


async def attach_image_to_article(
    session: AsyncSession,
    *,
    article: Article,
    settings: Settings,
    object_key: str,
    public_url: str | None,
    caption: str | None,
    sort_order: int | None,
    is_cover: bool,
    mime: str,
    width: int | None,
    height: int | None,
    source_url: str | None,
    license: str | None,
    imported_at,
    checksum: str | None = None,
) -> ArticleImage:
    if mime not in settings.allowed_image_mimes:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="unsupported_mime")

    count = await count_article_images(session, article.id)
    if count >= settings.article_images_max_count:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="image_limit_reached")

    storage = get_storage_backend(settings)
    resolved_public_url = public_url or storage.public_url(object_key)

    if is_cover:
        await _clear_cover_flags(session, article.id)

    if sort_order is None:
        sort_order = count

    image = ArticleImage(
        article_id=article.id,
        object_key=object_key,
        public_url=resolved_public_url,
        caption=caption,
        sort_order=sort_order,
        is_cover=is_cover,
        mime=mime,
        width=width,
        height=height,
        source_url=source_url,
        license=license,
        checksum=checksum,
        imported_at=imported_at,
    )
    session.add(image)
    await session.commit()
    await session.refresh(image)
    return image


async def _clear_cover_flags(session: AsyncSession, article_id: UUID) -> None:
    stmt = select(ArticleImage).where(
        ArticleImage.article_id == article_id,
        ArticleImage.is_cover.is_(True),
    )
    result = await session.execute(stmt)
    for row in result.scalars().all():
        row.is_cover = False


async def get_image_for_article(
    session: AsyncSession,
    *,
    article_id: UUID,
    image_id: UUID,
) -> ArticleImage | None:
    stmt = select(ArticleImage).where(
        ArticleImage.id == image_id,
        ArticleImage.article_id == article_id,
    )
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def update_article_image(
    session: AsyncSession,
    *,
    image: ArticleImage,
    caption: str | None,
    sort_order: int | None,
    is_cover: bool | None,
) -> ArticleImage:
    if is_cover is True:
        await _clear_cover_flags(session, image.article_id)
        image.is_cover = True
    elif is_cover is False:
        image.is_cover = False

    if caption is not None:
        image.caption = caption
    if sort_order is not None:
        image.sort_order = sort_order

    await session.commit()
    await session.refresh(image)
    return image


async def delete_article_image(
    session: AsyncSession,
    *,
    image: ArticleImage,
    settings: Settings,
) -> None:
    storage: StorageBackend = get_storage_backend(settings)
    await storage.delete(image.object_key)
    await session.delete(image)
    await session.commit()
