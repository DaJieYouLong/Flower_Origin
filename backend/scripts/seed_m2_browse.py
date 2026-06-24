"""M2 种子：扩展 demo-lian 浏览字段，并插入标签 + 示例 published 条目。"""

from __future__ import annotations

import asyncio

from sqlalchemy import delete, insert, select

from app.db.session import AsyncSessionLocal
from app.models.article import Article, ArticleStatus, Tag, article_tags
from app.models.article_alias import ArticleAlias
from app.models.article_slug_redirect import ArticleSlugRedirect

TAGS = [
    {"slug": "aquatic", "name_zh": "水生", "kind": "topic", "sort_order": 10},
    {"slug": "sun-loving", "name_zh": "喜阳", "kind": "topic", "sort_order": 20},
    {"slug": "shade-loving", "name_zh": "耐阴", "kind": "topic", "sort_order": 30},
    {"slug": "cool-climate", "name_zh": "冷凉", "kind": "topic", "sort_order": 40},
]

ARTICLES = [
    {
        "slug": "demo-lian",
        "title_zh": "莲",
        "summary_zh": "多年生水生植物，夏日大花，在中国文化中象征高洁。",
        "class_zh": "双子叶植物纲",
        "order_zh": "睡莲目",
        "family_zh": "睡莲科",
        "genus_zh": "莲属",
        "scientific_name": "Nelumbo nucifera",
        "tag_slugs": ["aquatic", "sun-loving"],
        "aliases": ["荷花", "芙蓉"],
        "legacy_slug": "demo-lian-legacy",
        "update_only": True,
        "phenology": {"bloom_month_start": 6, "bloom_month_end": 9, "bloom_season_tags": ["夏"]},
        "morphology": {
            "plant_habit": "水生",
            "leaf_phylotaxy": "互生",
            "leaf_texture": "蜡质",
            "leaf_persistence": "落叶",
            "display_roles": ["观花"],
            "inflorescence_type": "单生",
            "flower_symmetry": "辐射对称",
            "flower_colors": ["粉", "白"],
        },
        "care": {
            "light": "全日照",
            "watering": "保持湿润",
            "soil": "肥沃塘泥或专用睡莲土",
            "hardiness_zone": "USDA 5-10",
            "temperature_note": "夏季喜暖；北方池塘需防护越冬",
            "fertilizer_note": "生长季每月薄肥一次",
            "toxicity_note": "一般无性毒性；注意池塘生态与儿童安全",
        },
        "sources": [
            {
                "source_url": "https://www.gbif.org/species/3085085",
                "license": "CC BY 4.0",
                "display_name": "GBIF · Nelumbo nucifera",
                "verified_by_admin": True,
                "scraped_at": "2026-05-01T00:00:00Z",
            },
            {
                "source_url": "https://zh.wikipedia.org/wiki/%E8%8E%B2",
                "license": "CC BY-SA 4.0",
                "display_name": "维基百科 · 莲",
                "verified_by_admin": True,
            },
        ],
    },
    {
        "slug": "demo-chrysanthemum",
        "title_zh": "菊",
        "summary_zh": "秋季代表花卉之一，品种繁多，适合庭院与切花。",
        "class_zh": "双子叶植物纲",
        "order_zh": "菊目",
        "family_zh": "菊科",
        "genus_zh": "菊属",
        "scientific_name": "Chrysanthemum × morifolium",
        "body_zh": "M2 示例条目：菊。正文待编辑完善。",
        "tag_slugs": ["sun-loving"],
        "phenology": {"bloom_month_start": 9, "bloom_month_end": 11, "bloom_season_tags": ["秋"]},
        "morphology": {
            "plant_habit": "草本",
            "leaf_texture": "纸质",
            "leaf_persistence": "落叶",
            "display_roles": ["观花"],
            "flower_colors": ["黄", "白", "紫"],
        },
        "care": {
            "light": "全日照",
            "watering": "见干见湿",
            "soil": "排水良好、富含有机质的壤土",
            "fertilizer_note": "花期前追施磷钾肥",
            "temperature_note": "夏季高温时注意通风与遮阳",
        },
    },
    {
        "slug": "demo-hosta",
        "title_zh": "玉簪",
        "summary_zh": "耐阴宿根草本，叶面美观，适合北向或林下栽培。",
        "class_zh": "单子叶植物纲",
        "order_zh": "天门冬目",
        "family_zh": "天门冬科",
        "genus_zh": "玉簪属",
        "scientific_name": "Hosta plantaginea",
        "body_zh": "M2 示例条目：玉簪。正文待编辑完善。",
        "tag_slugs": ["shade-loving", "cool-climate"],
        "phenology": {"bloom_month_start": 6, "bloom_month_end": 8, "bloom_season_tags": ["夏"]},
        "morphology": {
            "plant_habit": "宿根草本",
            "leaf_texture": "纸质",
            "leaf_persistence": "落叶",
            "display_roles": ["观叶", "观花"],
            "flower_colors": ["白", "紫"],
        },
        "care": {
            "light": "耐阴",
            "watering": "保持土壤微润",
            "soil": "腐殖质丰富的疏松壤土",
            "temperature_note": "夏季避免暴晒；冬季地上部枯萎后覆土防寒",
        },
    },
    {
        "slug": "demo-mint",
        "title_zh": "薄荷",
        "summary_zh": "常见芳香草本，易繁殖，适合盆栽与料理点缀。",
        "class_zh": "双子叶植物纲",
        "order_zh": "唇形目",
        "family_zh": "唇形科",
        "genus_zh": "薄荷属",
        "scientific_name": "Mentha haplocalyx",
        "body_zh": "M2 示例条目：薄荷。正文待编辑完善。",
        "tag_slugs": ["sun-loving"],
        "phenology": {"bloom_month_start": 5, "bloom_month_end": 10, "bloom_season_tags": ["夏", "秋"]},
        "morphology": {
            "plant_habit": "草本",
            "leaf_texture": "纸质",
            "leaf_persistence": "落叶",
            "display_roles": ["芳香", "观叶"],
            "flower_colors": ["紫"],
        },
        "care": {
            "light": "半日照",
            "watering": "保持湿润",
            "soil": "疏松肥沃的盆栽土",
            "fertilizer_note": "生长季每两月薄肥一次",
            "toxicity_note": "芳香挥发较强；敏感人群注意通风",
        },
    },
]


async def _set_article_tags(session, article: Article, tags: list[Tag]) -> None:
    await session.execute(delete(article_tags).where(article_tags.c.article_id == article.id))
    if tags:
        await session.execute(
            insert(article_tags),
            [{"article_id": article.id, "tag_id": tag.id} for tag in tags],
        )


async def _set_article_aliases(session, article: Article, aliases: list[str]) -> None:
    await session.execute(delete(ArticleAlias).where(ArticleAlias.article_id == article.id))
    for index, alias in enumerate(aliases):
        session.add(
            ArticleAlias(
                article_id=article.id,
                alias=alias,
                sort_order=index * 10,
            ),
        )


async def _ensure_slug_redirect(
    session,
    *,
    article: Article,
    old_slug: str,
) -> None:
    existing = await session.scalar(
        select(ArticleSlugRedirect).where(ArticleSlugRedirect.old_slug == old_slug),
    )
    if existing is None:
        session.add(
            ArticleSlugRedirect(
                old_slug=old_slug,
                article_id=article.id,
                new_slug=article.slug,
            ),
        )
        print(f"seeded slug redirect {old_slug!r} -> {article.slug!r}")


async def _get_or_create_tag(session, spec: dict) -> Tag:
    tag = await session.scalar(select(Tag).where(Tag.slug == spec["slug"]))
    if tag is None:
        tag = Tag(
            slug=spec["slug"],
            name_zh=spec["name_zh"],
            kind=spec["kind"],
            sort_order=spec["sort_order"],
        )
        session.add(tag)
        await session.flush()
        print(f"seeded tag slug={tag.slug!r}")
    return tag


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        tag_by_slug: dict[str, Tag] = {}
        for spec in TAGS:
            tag_by_slug[spec["slug"]] = await _get_or_create_tag(session, spec)

        for spec in ARTICLES:
            article = await session.scalar(select(Article).where(Article.slug == spec["slug"]))
            if article is None:
                if spec.get("update_only"):
                    print(f"skip: article slug={spec['slug']!r} not found (run seed_m0 first)")
                    continue
                article = Article(
                    slug=spec["slug"],
                    title_zh=spec["title_zh"],
                    status=ArticleStatus.published,
                    body_zh=spec.get("body_zh"),
                    summary_zh=spec["summary_zh"],
                    class_zh=spec.get("class_zh"),
                    order_zh=spec.get("order_zh"),
                    family_zh=spec["family_zh"],
                    genus_zh=spec["genus_zh"],
                    scientific_name=spec.get("scientific_name"),
                )
                session.add(article)
                await session.flush()
                print(f"seeded article slug={article.slug!r}")
            else:
                article.summary_zh = spec["summary_zh"]
                article.class_zh = spec.get("class_zh")
                article.order_zh = spec.get("order_zh")
                article.family_zh = spec["family_zh"]
                article.genus_zh = spec["genus_zh"]
                if spec.get("scientific_name"):
                    article.scientific_name = spec["scientific_name"]
                if not spec.get("update_only") and article.body_zh is None:
                    article.body_zh = spec.get("body_zh")
                if article.status != ArticleStatus.published:
                    article.status = ArticleStatus.published
                print(f"updated article slug={article.slug!r}")

            desired_tags = [tag_by_slug[s] for s in spec["tag_slugs"]]
            await _set_article_tags(session, article, desired_tags)

            if "aliases" in spec:
                await _set_article_aliases(session, article, spec["aliases"])

            legacy_slug = spec.get("legacy_slug")
            if legacy_slug:
                await _ensure_slug_redirect(session, article=article, old_slug=legacy_slug)

            if "phenology" in spec:
                article.phenology = spec["phenology"]
            if "morphology" in spec:
                article.morphology = spec["morphology"]
            if "care" in spec:
                article.care = spec["care"]
            if "sources" in spec:
                article.sources = spec["sources"]

        await session.commit()
        print("seed_m2_browse: done")


def main() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    main()
