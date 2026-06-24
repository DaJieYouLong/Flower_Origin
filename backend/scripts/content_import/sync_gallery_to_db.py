#!/usr/bin/env python3
"""将 gallery_dataset.json 同步到 article_images（封面 + 图鉴多图）。"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import sys
from datetime import UTC, datetime
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[2]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from sqlalchemy import delete, func, select  # noqa: E402

from app.core.config import get_settings  # noqa: E402
from app.db.session import AsyncSessionLocal  # noqa: E402
from app.models.article import Article, ArticleStatus  # noqa: E402
from app.models.article_image import ArticleImage  # noqa: E402
from app.services.storage import get_storage_backend  # noqa: E402
from scripts.content_import.constants import license_allowed  # noqa: E402
from scripts.content_import.gallery import DEFAULT_GALLERY_SIZE, fetch_gallery_for_plant  # noqa: E402
from scripts.content_import.http_client import download_bytes  # noqa: E402
from scripts.content_import.import_to_db import MINI_PNG  # noqa: E402
from scripts.content_import.species_seed import SPECIES_SEED  # noqa: E402

GALLERY_PATH = Path(__file__).parent / "output" / "gallery_dataset.json"
SEED_BY_SLUG = {s["slug"]: s for s in SPECIES_SEED}

MIN_REAL_IMAGES = 4  # 已有 >=4 张非占位图则跳过（除非 --force）


def filename_for_index(index: int, url: str, mime: str | None) -> tuple[str, str]:
    url_lower = url.lower()
    if mime and "jpeg" in mime or url_lower.endswith((".jpg", ".jpeg")):
        ext, m = "jpg", "image/jpeg"
    elif mime and "webp" in mime or url_lower.endswith(".webp"):
        ext, m = "webp", "image/webp"
    else:
        ext, m = "jpg", "image/jpeg"
    name = "cover" if index == 0 else f"atlas-{index:02d}"
    return f"{name}.{ext}", m


async def is_placeholder_cover(session, article_id) -> bool:
    cover = await session.scalar(
        select(ArticleImage).where(
            ArticleImage.article_id == article_id,
            ArticleImage.is_cover.is_(True),
        )
    )
    if cover is None:
        return True
    return cover.width == 1 and cover.height == 1


async def count_real_images(session, article_id) -> int:
    count = await session.scalar(
        select(func.count())
        .select_from(ArticleImage)
        .where(
            ArticleImage.article_id == article_id,
            ~((ArticleImage.width == 1) & (ArticleImage.height == 1)),
        )
    )
    return int(count or 0)


async def sync_article_gallery(
    session,
    storage,
    article: Article,
    specs: list[dict],
    *,
    min_images: int,
) -> tuple[int, bool]:
    """返回 (写入张数, 是否全部真实图)。"""
    await session.execute(delete(ArticleImage).where(ArticleImage.article_id == article.id))

    downloaded: list[tuple[bytes, str, str, dict]] = []
    for spec in specs[: min_images * 2]:
        if len(downloaded) >= min_images:
            break
        url = spec.get("url")
        lic = spec.get("license")
        if not url or not lic or not license_allowed(lic):
            continue
        try:
            raw = download_bytes(url)
        except Exception:
            logging.warning("下载失败 %s %s", article.slug, url)
            continue
        mime = spec.get("mime")
        _, default_mime = filename_for_index(len(downloaded), url, mime)
        downloaded.append((raw, mime or default_mime, url, spec))

    saved = 0
    used_placeholder = False

    if not downloaded:
        object_key = f"articles/{article.id}/cover.png"
        await storage.put(object_key, MINI_PNG, "image/png")
        session.add(
            ArticleImage(
                article_id=article.id,
                object_key=object_key,
                public_url=storage.public_url(object_key),
                caption=f"{article.title_zh} · 图鉴封面（待补图）",
                sort_order=0,
                is_cover=True,
                mime="image/png",
                width=1,
                height=1,
                license="CC0-1.0",
                imported_at=datetime.now(UTC),
            )
        )
        return 1, False

    for index, (raw, mime, _url, spec) in enumerate(downloaded[:min_images]):
        filename, _ = filename_for_index(index, _url, mime)
        object_key = f"articles/{article.id}/{filename}"
        await storage.put(object_key, raw, mime)
        session.add(
            ArticleImage(
                article_id=article.id,
                object_key=object_key,
                public_url=storage.public_url(object_key),
                caption=spec.get("caption") or f"{article.title_zh} · 图鉴",
                sort_order=index * 10,
                is_cover=index == 0,
                mime=mime,
                source_url=spec.get("source_url"),
                license=spec.get("license"),
                imported_at=datetime.now(UTC),
            )
        )
        saved += 1

    return saved, saved >= 1 and saved >= min(min_images, len(specs))


async def run(
    *,
    force: bool = False,
    min_images: int = DEFAULT_GALLERY_SIZE,
    slug: str | None = None,
    placeholders_only: bool = False,
    thin_only: bool = False,
) -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    galleries: dict[str, list] = {}
    if GALLERY_PATH.exists():
        payload = json.loads(GALLERY_PATH.read_text(encoding="utf-8"))
        galleries = payload.get("galleries") or {}

    settings = get_settings()
    storage = get_storage_backend(settings)
    synced = skipped = 0

    async with AsyncSessionLocal() as session:
        stmt = select(Article).where(Article.status == ArticleStatus.published).order_by(Article.slug)
        if slug:
            stmt = stmt.where(Article.slug == slug)
        articles = (await session.scalars(stmt)).all()

        if placeholders_only:
            ph = await session.execute(
                select(Article.id).join(ArticleImage, ArticleImage.article_id == Article.id).where(
                    ArticleImage.is_cover.is_(True),
                    ArticleImage.width == 1,
                    ArticleImage.height == 1,
                )
            )
            ph_ids = {row[0] for row in ph.all()}
            articles = [a for a in articles if a.id in ph_ids]
            force = True
            min_images = max(min_images, 8)

        thin_ids: set = set()
        if thin_only:
            thin = await session.execute(
                select(ArticleImage.article_id, func.count())
                .group_by(ArticleImage.article_id)
                .having(func.count() <= 2)
            )
            thin_ids = {row[0] for row in thin.all()}
            articles = [a for a in articles if a.id in thin_ids]
            force = True

        for article in articles:
            real_count = await count_real_images(session, article.id)
            placeholder = await is_placeholder_cover(session, article.id)
            if not force and not placeholder and real_count >= MIN_REAL_IMAGES:
                logging.info("[SKIP] %s 已有 %d 张", article.slug, real_count)
                skipped += 1
                continue

            specs = galleries.get(article.slug)
            if not specs or placeholders_only or (thin_only and article.id in thin_ids):
                seed = SEED_BY_SLUG.get(article.slug, {})
                specs = fetch_gallery_for_plant(
                    title_zh=article.title_zh,
                    scientific_name=article.scientific_name or seed.get("scientific_name"),
                    wikipedia_zh=seed.get("wikipedia_zh") or article.title_zh,
                    target=max(min_images, 10),
                )

            if not specs:
                logging.warning("[NOIMG] %s 未找到可用图片", article.slug)
                continue

            n, ok = await sync_article_gallery(
                session, storage, article, specs, min_images=min_images
            )
            logging.info("[SYNC] %s → %d 张%s", article.slug, n, "" if ok else " (含占位)")
            synced += 1

        await session.commit()

    print(f"同步完成：{synced} 条，跳过 {skipped} 条")


def main() -> None:
    parser = argparse.ArgumentParser(description="同步图鉴多图到数据库")
    parser.add_argument("--force", action="store_true", help="覆盖已有真实图")
    parser.add_argument("--min-images", type=int, default=DEFAULT_GALLERY_SIZE)
    parser.add_argument("--slug", type=str, default=None)
    parser.add_argument("--placeholders-only", action="store_true", help="仅修复占位封面")
    parser.add_argument("--thin-only", action="store_true", help="仅图鉴张数≤2的条目")
    args = parser.parse_args()
    asyncio.run(
        run(
            force=args.force,
            min_images=args.min_images,
            slug=args.slug,
            placeholders_only=args.placeholders_only,
            thin_only=args.thin_only,
        )
    )


if __name__ == "__main__":
    main()
