#!/usr/bin/env python3
"""验证导入结果"""
import asyncio
from sqlalchemy import select, func
from app.db.session import AsyncSessionLocal
from app.models.article import Article, Tag

async def check():
    async with AsyncSessionLocal() as s:
        article_count = await s.scalar(select(func.count()).select_from(Article))
        tag_count = await s.scalar(select(func.count()).select_from(Tag))
        
        print(f"Articles: {article_count}")
        print(f"Tags: {tag_count}")
        
        result = await s.execute(select(Tag.slug, Tag.name_zh))
        print("Tags list:")
        for slug, name in result:
            print(f"  - {slug}: {name}")
        
        # 显示新导入的50条文章（排除demo-开头的旧数据）
        from sqlalchemy import not_
        articles_result = await s.execute(
            select(Article.slug, Article.title_zh)
            .where(not_(Article.slug.like('demo-%')))
            .where(not_(Article.slug.like('admin-%')))
            .order_by(Article.slug)
        )
        new_articles = list(articles_result)
        print(f"\nNew imported articles ({len(new_articles)}):")
        for slug, title in new_articles:
            print(f"  - {slug}: {title}")

if __name__ == "__main__":
    asyncio.run(check())
