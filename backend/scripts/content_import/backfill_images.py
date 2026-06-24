#!/usr/bin/env python3
"""为缺少封面图的条目补下图（下载失败时写占位图）。"""

from __future__ import annotations

import asyncio
import json
import logging
import sys
from datetime import UTC, datetime
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[2]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from sqlalchemy import func, select  # noqa: E402

from app.core.config import get_settings  # noqa: E402
from app.db.session import AsyncSessionLocal  # noqa: E402
from app.models.article import Article  # noqa: E402
from app.models.article_image import ArticleImage  # noqa: E402
from app.services.storage import get_storage_backend  # noqa: E402
from scripts.content_import.import_to_db import attach_image  # noqa: E402

DATASET_PATH = Path(__file__).parent / "output" / "scraped_100_dataset.json"


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    payload = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    images = payload.get("_images") or {}
    settings = get_settings()
    storage = get_storage_backend(settings)
    ok = 0
    async with AsyncSessionLocal() as session:
        rows = await session.execute(
            select(Article)
            .outerjoin(ArticleImage, ArticleImage.article_id == Article.id)
            .group_by(Article.id)
            .having(func.count(ArticleImage.id) == 0),
        )
        for article in rows.scalars().all():
            spec = images.get(article.slug)
            if await attach_image(session, storage, article, spec, download=True):
                ok += 1
                logging.info("image %s", article.slug)
            elif spec is None:
                await attach_image(session, storage, article, None, download=False)
                logging.info("placeholder %s", article.slug)
        await session.commit()
    print(f"backfill done: {ok} real images")


if __name__ == "__main__":
    asyncio.run(main())
