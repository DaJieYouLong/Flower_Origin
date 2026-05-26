"""M3 种子：为 demo-lian 写入示例图鉴图（本地 storage + article_images）。"""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from sqlalchemy import delete, select

from app.core.config import get_settings
from app.db.session import AsyncSessionLocal
from app.models.article import Article
from app.models.article_image import ArticleImage
from app.services.storage import get_storage_backend

# 1x1 PNG（占位图，便于本地联调 /media）
MINI_PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00"
    b"\x01\x01\x01\x00\x18\xdd\x8d\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)

DEMO_IMAGES = [
    {
        "filename": "cover.png",
        "caption": "莲 · 示例封面图（M3 占位）",
        "sort_order": 0,
        "is_cover": True,
    },
    {
        "filename": "atlas-1.png",
        "caption": "莲 · 图鉴示例图 1",
        "sort_order": 10,
        "is_cover": False,
    },
]


async def main() -> None:
    settings = get_settings()
    storage = get_storage_backend(settings)

    async with AsyncSessionLocal() as session:
        article = await session.scalar(select(Article).where(Article.slug == "demo-lian"))
        if article is None:
            print("demo-lian not found; run seed_m0_article.py and seed_m2_browse.py first.")
            return

        await session.execute(delete(ArticleImage).where(ArticleImage.article_id == article.id))

        for spec in DEMO_IMAGES:
            object_key = f"articles/{article.id}/{spec['filename']}"
            await storage.put(object_key, MINI_PNG, "image/png")
            public_url = storage.public_url(object_key)
            session.add(
                ArticleImage(
                    article_id=article.id,
                    object_key=object_key,
                    public_url=public_url,
                    caption=spec["caption"],
                    sort_order=spec["sort_order"],
                    is_cover=spec["is_cover"],
                    mime="image/png",
                    width=1,
                    height=1,
                    license="CC0-1.0",
                    imported_at=datetime.now(UTC),
                )
            )

        await session.commit()
        print(f"Seeded {len(DEMO_IMAGES)} article_images for demo-lian ({article.id}).")


if __name__ == "__main__":
    asyncio.run(main())
