#!/usr/bin/env python3
"""图鉴图片覆盖统计。"""
import asyncio
from sqlalchemy import func, select

from app.db.session import AsyncSessionLocal
from app.models.article import Article, ArticleStatus
from app.models.article_image import ArticleImage


async def main() -> None:
    async with AsyncSessionLocal() as s:
        pub = await s.scalar(
            select(func.count()).select_from(Article).where(Article.status == ArticleStatus.published)
        )
        imgs = await s.scalar(select(func.count()).select_from(ArticleImage))
        placeholder_covers = await s.scalar(
            select(func.count())
            .select_from(ArticleImage)
            .where(ArticleImage.is_cover.is_(True), ArticleImage.width == 1, ArticleImage.height == 1)
        )
        subq = (
            select(ArticleImage.article_id, func.count().label("n"))
            .group_by(ArticleImage.article_id)
            .subquery()
        )
        avg_n = await s.scalar(select(func.avg(subq.c.n)))
        multi = await s.scalar(select(func.count()).select_from(subq).where(subq.c.n > 1))
        zero = await s.scalar(
            select(func.count())
            .select_from(Article)
            .where(
                Article.status == ArticleStatus.published,
                ~Article.id.in_(select(ArticleImage.article_id)),
            )
        )
        print(f"published={pub} total_images={imgs} placeholder_covers={placeholder_covers}")
        print(f"articles_with_gallery(>1)={multi} avg_images_per_article={float(avg_n or 0):.1f} no_images={zero}")


if __name__ == "__main__":
    asyncio.run(main())
