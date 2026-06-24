#!/usr/bin/env python3
"""Seed 50条花卉数据到数据库"""

import asyncio
import json
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.session import AsyncSessionLocal
from app.models.article import Article, ArticleStatus, Tag

# 数据文件路径
DATA_FILE = Path(__file__).parent / "seed_50_flowers_dataset.json"

# 必需标签定义
REQUIRED_TAGS = {
    "aquatic": {"name_zh": "水生", "kind": "use"},
    "sun-loving": {"name_zh": "喜阳", "kind": "use"},
    "shade-loving": {"name_zh": "耐阴", "kind": "use"},
    "cool-climate": {"name_zh": "冷凉", "kind": "season"},
}


async def ensure_tags(session, tag_slugs: list[str]) -> dict[str, Tag]:
    """确保所有必需标签存在，返回 slug -> Tag 映射"""
    # 先检查现有标签
    result = await session.execute(select(Tag).where(Tag.slug.in_(tag_slugs)))
    existing_tags = {tag.slug: tag for tag in result.scalars().all()}
    
    # 创建缺失的标签
    tags_to_create = []
    for slug in tag_slugs:
        if slug not in existing_tags:
            if slug in REQUIRED_TAGS:
                tag_info = REQUIRED_TAGS[slug]
                tag = Tag(
                    slug=slug,
                    name_zh=tag_info["name_zh"],
                    kind=tag_info["kind"],
                )
                tags_to_create.append(tag)
                existing_tags[slug] = tag
                print(f"[TAG] 创建标签: {slug} ({tag_info['name_zh']})")
    
    if tags_to_create:
        session.add_all(tags_to_create)
        await session.flush()  # 获取ID
    
    return existing_tags


async def import_articles(session, articles_data: list[dict]) -> tuple[int, int]:
    """导入文章数据，返回 (created_count, skipped_count)"""
    created = 0
    skipped = 0
    
    # 收集所有需要的标签
    all_tag_slugs = set()
    for data in articles_data:
        all_tag_slugs.update(data.get("tag_slugs", []))
    
    # 确保标签存在
    tag_map = await ensure_tags(session, list(all_tag_slugs))
    
    for data in articles_data:
        slug = data["slug"]
        
        # 检查是否已存在
        existing = await session.scalar(select(Article).where(Article.slug == slug))
        if existing is not None:
            print(f"[SKIP] 文章已存在: {slug}")
            skipped += 1
            continue
        
        # 创建文章
        article = Article(
            slug=slug,
            title_zh=data["title_zh"],
            status=ArticleStatus.published,
            body_zh=data["body_zh"],
            summary_zh=data.get("summary_zh"),
            family_zh=data.get("family_zh"),
            genus_zh=data.get("genus_zh"),
            scientific_name=data.get("scientific_name"),
            phenology=data.get("phenology", {}),
            morphology=data.get("morphology", {}),
            care=data.get("care", {}),
            sources=data.get("sources", []),
        )
        
        # 关联标签
        for tag_slug in data.get("tag_slugs", []):
            if tag_slug in tag_map:
                article.tags.append(tag_map[tag_slug])
        
        session.add(article)
        created += 1
        print(f"[CREATE] 导入文章: {slug} - {data['title_zh']}")
    
    await session.commit()
    return created, skipped


async def seed() -> None:
    """主入口"""
    # 读取数据文件
    if not DATA_FILE.exists():
        print(f"[ERROR] 数据文件不存在: {DATA_FILE}")
        return
    
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    articles_data = data.get("articles", [])
    print(f"[INFO] 从数据文件读取 {len(articles_data)} 条花卉数据")
    
    async with AsyncSessionLocal() as session:
        created, skipped = await import_articles(session, articles_data)
        
        print(f"\n[SUMMARY]")
        print(f"  成功导入: {created} 条")
        print(f"  跳过(已存在): {skipped} 条")
        print(f"  总计: {created + skipped} 条")


def main() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    main()
