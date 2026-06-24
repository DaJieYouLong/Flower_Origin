#!/usr/bin/env python3
"""列出仍为 1x1 占位封面的条目 slug。"""
import asyncio
from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models.article import Article, ArticleStatus
from app.models.article_image import ArticleImage


async def main() -> None:
    async with AsyncSessionLocal() as s:
        rows = await s.execute(
            select(Article.slug, Article.title_zh, Article.scientific_name)
            .join(ArticleImage, ArticleImage.article_id == Article.id)
            .where(
                Article.status == ArticleStatus.published,
                ArticleImage.is_cover.is_(True),
                ArticleImage.width == 1,
                ArticleImage.height == 1,
            )
            .order_by(Article.slug),
        )
        items = rows.all()
        print("count", len(items))
        for slug, title, sci in items:
            print(slug, title, sci or "")


if __name__ == "__main__":
    asyncio.run(main())
