"""M0 种子：插入 slug=demo-lian 的 published 示例条目。"""

from __future__ import annotations

import asyncio

from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models.article import Article, ArticleStatus

DEMO_SLUG = "demo-lian"
DEMO_TITLE = "莲"
DEMO_BODY = """# 莲

**莲**（*Nelumbo nucifera*）为睡莲科莲属多年生水生植物，在中国文化中象征「出淤泥而不染」。

## 识别要点

- 圆形大叶片，常浮于水面或挺出水面
- 花大而醒目，花瓣多层
- 花后结莲蓬，内含莲子

## 养护参考（科普）

- 喜全日照至半日照
- 需稳定浅水或缸栽环境
- 越冬依品种与地域差异较大

> 本文为 M0 示例数据，仅供 API 与前台联调；正式内容需经编辑审核与来源标注。
"""


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        existing = await session.scalar(select(Article).where(Article.slug == DEMO_SLUG))
        if existing is not None:
            print(f"skip: article slug={DEMO_SLUG!r} already exists")
            return

        article = Article(
            slug=DEMO_SLUG,
            title_zh=DEMO_TITLE,
            status=ArticleStatus.published,
            body_zh=DEMO_BODY,
        )
        session.add(article)
        await session.commit()
        print(f"seeded: article slug={DEMO_SLUG!r} id={article.id}")


def main() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    main()
