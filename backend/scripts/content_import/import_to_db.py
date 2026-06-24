#!/usr/bin/env python3
"""将 scraped_100_dataset.json 写入 PostgreSQL + 对象存储。"""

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

from sqlalchemy import delete, insert, select  # noqa: E402

from app.core.config import get_settings  # noqa: E402
from app.db.session import AsyncSessionLocal  # noqa: E402
from app.models.article import Article, ArticleStatus, Tag, article_tags  # noqa: E402
from app.models.article_alias import ArticleAlias  # noqa: E402
from app.models.article_image import ArticleImage  # noqa: E402
from app.services.search_document import refresh_search_document  # noqa: E402
from app.services.storage import get_storage_backend  # noqa: E402
from scripts.content_import.constants import license_allowed  # noqa: E402
from scripts.content_import.http_client import download_bytes  # noqa: E402

DATASET_PATH = Path(__file__).parent / "output" / "scraped_100_dataset.json"

TOPIC_TAGS = {
    "aquatic": {"name_zh": "水生专题", "kind": "topic", "sort_order": 10},
    "sun-loving": {"name_zh": "喜阳精选", "kind": "topic", "sort_order": 20},
    "shade-loving": {"name_zh": "耐阴精选", "kind": "topic", "sort_order": 30},
    "cool-climate": {"name_zh": "冷凉地区", "kind": "topic", "sort_order": 40},
}

MINI_PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00"
    b"\x01\x01\x01\x00\x18\xdd\x8d\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)


def guess_ext(content_type: str | None, url: str) -> tuple[str, str]:
    url_lower = url.lower()
    if content_type and "jpeg" in content_type or url_lower.endswith((".jpg", ".jpeg")):
        return "image/jpeg", "cover.jpg"
    if content_type and "webp" in content_type or url_lower.endswith(".webp"):
        return "image/webp", "cover.webp"
    return "image/png", "cover.png"


async def ensure_tags(session) -> dict[str, Tag]:
    by_slug: dict[str, Tag] = {}
    for slug, spec in TOPIC_TAGS.items():
        tag = await session.scalar(select(Tag).where(Tag.slug == slug))
        if tag is None:
            tag = Tag(
                slug=slug,
                name_zh=spec["name_zh"],
                kind=spec["kind"],
                sort_order=spec["sort_order"],
            )
            session.add(tag)
            await session.flush()
        by_slug[slug] = tag
    return by_slug


async def set_tags(session, article: Article, tag_map: dict[str, Tag], slugs: list[str]) -> None:
    await session.execute(delete(article_tags).where(article_tags.c.article_id == article.id))
    rows = [{"article_id": article.id, "tag_id": tag_map[s].id} for s in slugs if s in tag_map]
    if rows:
        await session.execute(insert(article_tags), rows)


async def set_aliases(session, article: Article, aliases: list[str]) -> None:
    await session.execute(delete(ArticleAlias).where(ArticleAlias.article_id == article.id))
    for idx, alias in enumerate(aliases):
        cleaned = alias.strip()
        if cleaned and cleaned != article.title_zh:
            session.add(ArticleAlias(article_id=article.id, alias=cleaned, sort_order=idx * 10))


async def attach_image(
    session,
    storage,
    article: Article,
    image_spec: dict | None,
    *,
    download: bool,
) -> bool:
    await session.execute(delete(ArticleImage).where(ArticleImage.article_id == article.id))
    if not image_spec or not download:
        object_key = f"articles/{article.id}/cover.png"
        await storage.put(object_key, MINI_PNG, "image/png")
        session.add(
            ArticleImage(
                article_id=article.id,
                object_key=object_key,
                public_url=storage.public_url(object_key),
                caption=f"{article.title_zh} · 图鉴封面",
                sort_order=0,
                is_cover=True,
                mime="image/png",
                width=1,
                height=1,
                source_url=image_spec.get("source_url") if image_spec else None,
                license=image_spec.get("license") if image_spec else "CC0-1.0",
                imported_at=datetime.now(UTC),
            )
        )
        return bool(image_spec)

    if not license_allowed(image_spec.get("license")):
        logging.warning("许可不允许，使用占位图 %s", article.slug)
        return await attach_image(session, storage, article, image_spec, download=False)

    try:
        raw = download_bytes(image_spec["url"])
    except Exception:
        logging.warning("图片下载失败，使用占位图 %s %s", article.slug, image_spec.get("url"))
        return await attach_image(session, storage, article, image_spec, download=False)
    mime, filename = guess_ext(None, image_spec["url"])
    object_key = f"articles/{article.id}/{filename}"
    await storage.put(object_key, raw, mime)
    session.add(
        ArticleImage(
            article_id=article.id,
            object_key=object_key,
            public_url=storage.public_url(object_key),
            caption=image_spec.get("caption") or f"{article.title_zh} · 图鉴封面",
            sort_order=0,
            is_cover=True,
            mime=mime,
            source_url=image_spec.get("source_url"),
            license=image_spec.get("license"),
            imported_at=datetime.now(UTC),
        )
    )
    return True


async def apply_text_fields(article: Article, data: dict) -> None:
    """更新正文/摘要/结构化字段（不覆盖 slug、不改图片）。"""
    if data.get("body_zh"):
        article.body_zh = data["body_zh"]
    if data.get("summary_zh"):
        article.summary_zh = data["summary_zh"]
    if data.get("care"):
        article.care = data["care"]
    if data.get("phenology"):
        article.phenology = data["phenology"]
    if data.get("morphology"):
        article.morphology = data["morphology"]
    if data.get("scientific_name"):
        article.scientific_name = data["scientific_name"]


async def import_articles(
    *,
    status: ArticleStatus,
    download_images: bool,
    dry_run: bool,
    refresh_existing: bool,
) -> tuple[int, int, int, int]:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"数据集不存在，请先运行 pipeline: {DATASET_PATH}")

    payload = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    images = payload.get("_images") or {}
    articles_data = payload.get("articles") or []

    settings = get_settings()
    storage = get_storage_backend(settings)
    created = skipped = images_ok = updated = 0

    async with AsyncSessionLocal() as session:
        tag_map = await ensure_tags(session)
        for data in articles_data:
            slug = data["slug"]
            existing = await session.scalar(select(Article).where(Article.slug == slug))
            if existing is not None:
                if refresh_existing:
                    await apply_text_fields(existing, data)
                    alias_rows = await session.scalars(
                        select(ArticleAlias.alias).where(ArticleAlias.article_id == existing.id)
                    )
                    refresh_search_document(existing, aliases=list(alias_rows.all()))
                    updated += 1
                    logging.info("[UPDATE] %s 文本字段", slug)
                else:
                    logging.info("[SKIP] %s 已存在", slug)
                    skipped += 1
                continue

            article = Article(
                slug=slug,
                title_zh=data["title_zh"],
                status=status,
                body_zh=data.get("body_zh"),
                summary_zh=data.get("summary_zh"),
                family_zh=data.get("family_zh"),
                genus_zh=data.get("genus_zh"),
                class_zh=data.get("class_zh"),
                order_zh=data.get("order_zh"),
                scientific_name=data.get("scientific_name"),
                phenology=data.get("phenology") or {},
                morphology=data.get("morphology") or {},
                care=data.get("care") or {},
                sources=data.get("sources") or [],
            )
            session.add(article)
            await session.flush()

            await set_aliases(session, article, data.get("aliases") or [])
            await set_tags(session, article, tag_map, data.get("tag_slugs") or [])
            refresh_search_document(article, aliases=data.get("aliases") or [])

            if await attach_image(session, storage, article, images.get(slug), download=download_images):
                images_ok += 1

            created += 1
            logging.info("[CREATE] %s - %s", slug, data["title_zh"])

        if dry_run:
            await session.rollback()
            logging.info("DRY RUN：已回滚")
        else:
            await session.commit()

    return created, skipped, images_ok, updated


def main() -> None:
    import sys

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="导入抓取数据到数据库")
    parser.add_argument("--status", choices=["draft", "published"], default="published")
    parser.add_argument("--download-images", action="store_true", default=True)
    parser.add_argument("--no-download-images", action="store_false", dest="download_images")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--refresh-existing",
        action="store_true",
        help="已存在条目：仅刷新 summary/body/care/phenology/morphology",
    )
    args = parser.parse_args()
    status = ArticleStatus.published if args.status == "published" else ArticleStatus.draft
    created, skipped, images_ok, updated = asyncio.run(
        import_articles(
            status=status,
            download_images=args.download_images,
            dry_run=args.dry_run,
            refresh_existing=args.refresh_existing,
        )
    )
    print(f"导入完成：新建 {created}，更新 {updated}，跳过 {skipped}，封面图 {images_ok}")


if __name__ == "__main__":
    main()
