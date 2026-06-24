#!/usr/bin/env python3
"""将已发布条目补全为「字段齐全」的演示数据：分类学、形态 V1、花期、养护、来源、标签、图鉴占位图。"""

from __future__ import annotations

import asyncio
import json
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import delete, func, insert, select
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.db.session import AsyncSessionLocal
from app.models.article import Article, ArticleStatus, Tag, article_tags
from app.models.article_alias import ArticleAlias
from app.models.article_image import ArticleImage
from app.services.search_document import refresh_search_document
from app.services.storage import get_storage_backend

DATA_FILE = Path(__file__).parent / "seed_50_flowers_dataset.json"

MINI_PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00"
    b"\x01\x01\x01\x00\x18\xdd\x8d\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)

TOPIC_TAGS = {
    "aquatic": {"name_zh": "水生专题", "kind": "topic", "sort_order": 10},
    "sun-loving": {"name_zh": "喜阳精选", "kind": "topic", "sort_order": 20},
    "shade-loving": {"name_zh": "耐阴精选", "kind": "topic", "sort_order": 30},
    "cool-climate": {"name_zh": "冷凉地区", "kind": "topic", "sort_order": 40},
}

# demo slug -> seed_50 JSON slug（补全正文/形态等）
DEMO_CANONICAL_SLUG: dict[str, str] = {
    "demo-lian": "lian",
    "demo-chrysanthemum": "juhua",
}

# 无 JSON 匹配时的兜底（测试条目等）
FALLBACK_BY_SLUG: dict[str, dict[str, str]] = {
    "admin-test-rose": {
        "family_zh": "蔷薇科",
        "genus_zh": "蔷薇属",
        "scientific_name": "Rosa chinensis Jacq.",
        "summary_zh": "测试用玫瑰条目，用于管理端与图鉴联调。",
    },
}


def infer_taxonomy_from_title(title: str) -> dict[str, str]:
    if "玫瑰" in title or "月季" in title:
        return {
            "family_zh": "蔷薇科",
            "genus_zh": "蔷薇属",
            "scientific_name": "Rosa chinensis Jacq.",
        }
    return {}

FAMILY_TAXONOMY: dict[str, tuple[str, str]] = {
    "睡莲科": ("双子叶植物纲", "睡莲目"),
    "蔷薇科": ("双子叶植物纲", "蔷薇目"),
    "菊科": ("双子叶植物纲", "菊目"),
    "唇形科": ("双子叶植物纲", "唇形目"),
    "天门冬科": ("单子叶植物纲", "天门冬目"),
    "百合科": ("单子叶植物纲", "百合目"),
    "石蒜科": ("单子叶植物纲", "天门冬目"),
    "兰科": ("单子叶植物纲", "天门冬目"),
    "木犀科": ("双子叶植物纲", "唇形目"),
    "芍药科": ("双子叶植物纲", "虎耳草目"),
    "茄科": ("双子叶植物纲", "茄目"),
    "毛茛科": ("双子叶植物纲", "毛茛目"),
    "夹竹桃科": ("双子叶植物纲", "龙胆目"),
    "绣球科": ("双子叶植物纲", "虎耳草目"),
    "忍冬科": ("双子叶植物纲", "川续断目"),
    "凤仙花科": ("双子叶植物纲", "锦葵目"),
    "堇菜科": ("双子叶植物纲", "金虎尾目"),
    "酢浆草科": ("双子叶植物纲", "牻牛儿苗目"),
    "萝藦科": ("双子叶植物纲", "龙胆目"),
    "木兰科": ("双子叶植物纲", "木兰目"),
    "仙人掌科": ("双子叶植物纲", "石竹目"),
    "五加科": ("双子叶植物纲", "川续断目"),
    "报春花科": ("双子叶植物纲", "杜鹃花目"),
    "旋花科": ("双子叶植物纲", "茄目"),
    "南天竹科": ("双子叶植物纲", "毛茛目"),
    "棕榈科": ("单子叶植物纲", "棕榈目"),
    "禾本科": ("单子叶植物纲", "禾本目"),
    "泽泻科": ("单子叶植物纲", "泽泻目"),
    "鸢尾科": ("单子叶植物纲", "天门冬目"),
    "薯蓣科": ("单子叶植物纲", "薯蓣目"),
}

EVERGREEN_HINTS = frozenset(
    {
        "桂花",
        "万年青",
        "广玉兰",
        "茶花",
        "茶",
        "杜鹃",
        "铁线蕨",
        "常春藤",
        "侧柏",
        "香樟",
        "月桂",
        "含笑",
        "栀子",
    }
)

AROMATIC_HINTS = frozenset({"薄荷", "桂花", "水仙", "茉莉", "薰衣草", "罗勒", "迷迭香", "百合", "含笑"})

FOLIAGE_HINTS = frozenset({"玉簪", "蕨", "绿萝", "吊兰", "常春藤", "万年青", "君子兰"})

DEFAULT_CARE = {
    "light": "半日照",
    "watering": "见干见湿",
    "soil": "疏松肥沃、排水良好的壤土",
    "hardiness_zone": "USDA 6-9",
    "temperature_note": "避免长期积水与极端高温暴晒",
    "fertilizer_note": "生长季薄肥勤施，花前可增施磷钾肥",
    "toxicity_note": None,
}

DEFAULT_PHENOLOGY = {
    "bloom_month_start": 5,
    "bloom_month_end": 9,
    "bloom_season_tags": ["夏"],
}


def load_json_catalog() -> dict[str, dict]:
    if not DATA_FILE.exists():
        return {}
    payload = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    return {item["slug"]: item for item in payload.get("articles", [])}


def merge_dict(base: dict | None, patch: dict | None) -> dict:
    out = dict(base or {})
    for key, value in (patch or {}).items():
        if value is None:
            continue
        if isinstance(value, list) and not value:
            continue
        if isinstance(value, str) and not value.strip():
            continue
        if key not in out or out[key] in (None, "", [], {}):
            out[key] = value
    return out


def infer_taxonomy(family_zh: str | None) -> tuple[str | None, str | None]:
    if not family_zh:
        return None, None
    return FAMILY_TAXONOMY.get(family_zh, ("双子叶植物纲", "蔷薇目"))


def infer_leaf_texture(morphology: dict, title: str) -> str:
    habit = morphology.get("plant_habit")
    if habit == "水生":
        return "蜡质"
    if habit == "多肉" or "仙人掌" in title or "芦荟" in title:
        return "肉质"
    if morphology.get("leaf_phylotaxy") == "对生" and any(h in title for h in ("桂花", "茉莉", "栀子")):
        return "皮革质"
    if "兰" in title and title != "兰花":
        return "肉质"
    if title == "兰花":
        return "皮革质"
    return "纸质"


def infer_leaf_persistence(morphology: dict, title: str) -> str:
    if any(h in title for h in EVERGREEN_HINTS):
        return "常绿"
    habit = morphology.get("plant_habit")
    if habit in {"灌木", "乔木", "亚灌木"} and any(h in title for h in ("松", "柏", "桂", "茶")):
        return "常绿"
    if habit in {"草本", "宿根草本", "球根／鳞茎类", "藤本", "水生"}:
        return "落叶"
    if habit in {"灌木", "乔木"}:
        return "落叶"
    return "半常绿"


def infer_display_roles(morphology: dict, title: str, tag_slugs: list[str]) -> list[str]:
    roles: list[str] = list(morphology.get("display_roles") or [])
    habit = morphology.get("plant_habit")
    colors = morphology.get("flower_colors") or []

    def add(role: str) -> None:
        if role not in roles:
            roles.append(role)

    if colors:
        add("观花")
    if habit == "水生":
        add("观花")
    if any(h in title for h in AROMATIC_HINTS):
        add("芳香")
    if any(h in title for h in FOLIAGE_HINTS) or "shade-loving" in tag_slugs:
        add("观叶")
    if habit == "藤本" or "藤" in title or "爬山虎" in title:
        add("攀援")
    if "仙人掌" in title or "多肉" in title or habit == "多肉":
        add("多肉")
    if not roles:
        add("观花")
    return roles


def enrich_morphology(morphology: dict | None, *, title: str, tag_slugs: list[str]) -> dict:
    merged = dict(morphology or {})
    if not merged.get("plant_habit"):
        merged["plant_habit"] = "草本"
    if not merged.get("leaf_phylotaxy"):
        merged["leaf_phylotaxy"] = "互生"
    if not merged.get("leaf_shape_simple"):
        merged["leaf_shape_simple"] = "卵形"
    if not merged.get("inflorescence_type"):
        merged["inflorescence_type"] = "单生"
    if not merged.get("flower_symmetry"):
        merged["flower_symmetry"] = "辐射对称"
    if not merged.get("flower_colors"):
        merged["flower_colors"] = ["白"]
    if not merged.get("leaf_texture"):
        merged["leaf_texture"] = infer_leaf_texture(merged, title)
    if not merged.get("leaf_persistence"):
        merged["leaf_persistence"] = infer_leaf_persistence(merged, title)
    merged["display_roles"] = infer_display_roles(merged, title, tag_slugs)
    return merged


def default_source(scientific_name: str | None, title_zh: str) -> list[dict]:
    if scientific_name:
        slug = scientific_name.replace(" ", "_").replace("×", "x")
        return [
            {
                "source_url": f"https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:{slug}",
                "license": "CC BY 4.0",
                "display_name": "Kew's Plants of the World Online",
                "verified_by_admin": True,
            }
        ]
    return [
        {
            "source_url": "https://www.gbif.org/",
            "license": "CC BY 4.0",
            "display_name": f"GBIF · {title_zh}",
            "verified_by_admin": False,
        }
    ]


def infer_tags(article: Article, catalog: dict | None) -> list[str]:
    if catalog and catalog.get("tag_slugs"):
        return list(catalog["tag_slugs"])
    existing = [t.slug for t in article.tags]
    if existing:
        return existing
    care = article.care or {}
    light = str(care.get("light") or "")
    habit = str((article.morphology or {}).get("plant_habit") or "")
    tags: list[str] = []
    if "耐阴" in light or "散射" in light:
        tags.append("shade-loving")
    elif "全日照" in light or "向阳" in light:
        tags.append("sun-loving")
    if habit == "水生":
        tags.append("aquatic")
    if not tags:
        tags.append("sun-loving")
    return tags


async def ensure_topic_tags(session) -> dict[str, Tag]:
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
        else:
            tag.name_zh = spec["name_zh"]
            tag.kind = spec["kind"]
            tag.sort_order = spec["sort_order"]
        by_slug[slug] = tag
    return by_slug


async def set_article_tags(session, article: Article, tag_map: dict[str, Tag], slugs: list[str]) -> None:
    await session.execute(delete(article_tags).where(article_tags.c.article_id == article.id))
    rows = [
        {"article_id": article.id, "tag_id": tag_map[slug].id}
        for slug in slugs
        if slug in tag_map
    ]
    if rows:
        await session.execute(insert(article_tags), rows)


async def set_aliases(session, article: Article, aliases: list[str]) -> None:
    await session.execute(delete(ArticleAlias).where(ArticleAlias.article_id == article.id))
    for index, alias in enumerate(aliases):
        cleaned = alias.strip()
        if not cleaned:
            continue
        session.add(ArticleAlias(article_id=article.id, alias=cleaned, sort_order=index * 10))


async def ensure_placeholder_image(
    session,
    storage,
    article: Article,
    *,
    replace: bool = False,
) -> bool:
    count = await session.scalar(
        select(func.count(ArticleImage.id)).where(ArticleImage.article_id == article.id),
    )
    if count and not replace:
        return False
    if replace and count:
        await session.execute(delete(ArticleImage).where(ArticleImage.article_id == article.id))

    object_key = f"articles/{article.id}/cover.png"
    await storage.put(object_key, MINI_PNG, "image/png")
    session.add(
        ArticleImage(
            article_id=article.id,
            object_key=object_key,
            public_url=storage.public_url(object_key),
            caption=f"{article.title_zh} · 图鉴占位图",
            sort_order=0,
            is_cover=True,
            mime="image/png",
            width=1,
            height=1,
            license="CC0-1.0",
            imported_at=datetime.now(UTC),
        )
    )
    return True


def resolve_catalog(slug: str, catalog_by_slug: dict[str, dict]) -> dict | None:
    if slug in catalog_by_slug:
        return catalog_by_slug[slug]
    alias = DEMO_CANONICAL_SLUG.get(slug)
    if alias and alias in catalog_by_slug:
        return catalog_by_slug[alias]
    return None


async def backfill_article(
    session,
    article: Article,
    catalog_by_slug: dict[str, dict],
    tag_map: dict[str, Tag],
) -> list[str]:
    changes: list[str] = []
    catalog = resolve_catalog(article.slug, catalog_by_slug)
    fallback = FALLBACK_BY_SLUG.get(article.slug) or infer_taxonomy_from_title(article.title_zh)

    if catalog:
        for field in ("title_zh", "summary_zh", "body_zh", "family_zh", "genus_zh", "scientific_name"):
            value = catalog.get(field)
            if value and getattr(article, field) in (None, ""):
                setattr(article, field, value)
                changes.append(field)
        if catalog.get("class_zh") and not article.class_zh:
            article.class_zh = catalog["class_zh"]
            changes.append("class_zh")
        if catalog.get("order_zh") and not article.order_zh:
            article.order_zh = catalog["order_zh"]
            changes.append("order_zh")

    if fallback:
        for field in ("summary_zh", "family_zh", "genus_zh", "scientific_name"):
            value = fallback.get(field)
            if value and getattr(article, field) in (None, ""):
                setattr(article, field, value)
                changes.append(field)

    cls, order = infer_taxonomy(article.family_zh)
    if cls:
        article.class_zh = cls
        changes.append("class_zh")
    if order:
        article.order_zh = order
        changes.append("order_zh")

    tag_slugs = infer_tags(article, catalog)
    phenology = merge_dict(DEFAULT_PHENOLOGY, catalog.get("phenology") if catalog else None)
    phenology = merge_dict(phenology, article.phenology)
    if phenology != (article.phenology or {}):
        article.phenology = phenology
        changes.append("phenology")

    morphology = merge_dict({}, catalog.get("morphology") if catalog else None)
    morphology = merge_dict(morphology, article.morphology)
    morphology = enrich_morphology(morphology, title=article.title_zh, tag_slugs=tag_slugs)
    if morphology != (article.morphology or {}):
        article.morphology = morphology
        changes.append("morphology")

    care = merge_dict(DEFAULT_CARE, catalog.get("care") if catalog else None)
    care = merge_dict(care, article.care)
    if care != (article.care or {}):
        article.care = care
        changes.append("care")

    sources = catalog.get("sources") if catalog else None
    if not article.sources or article.sources == []:
        article.sources = sources or default_source(article.scientific_name, article.title_zh)
        changes.append("sources")

    aliases = catalog.get("aliases") if catalog else None
    if aliases:
        await set_aliases(session, article, aliases)
        changes.append("aliases")

    await set_article_tags(session, article, tag_map, tag_slugs)
    changes.append("tags")

    alias_values = aliases or [a.alias for a in article.aliases]
    refresh_search_document(article, alias_values)
    changes.append("search_document")
    return changes


async def seed(*, add_images: bool = True) -> None:
    settings = get_settings()
    storage = get_storage_backend(settings)
    catalog_by_slug = load_json_catalog()

    async with AsyncSessionLocal() as session:
        tag_map = await ensure_topic_tags(session)
        result = await session.execute(
            select(Article)
            .options(selectinload(Article.tags), selectinload(Article.aliases))
            .where(Article.status == ArticleStatus.published)
            .order_by(Article.slug),
        )
        articles = list(result.scalars().all())
        print(f"[INFO] 补全 {len(articles)} 条已发布条目")

        image_added = 0
        for article in articles:
            changes = await backfill_article(session, article, catalog_by_slug, tag_map)
            if add_images:
                if await ensure_placeholder_image(session, storage, article):
                    image_added += 1
                    changes.append("images")
            if changes:
                print(f"  [{article.slug}] {', '.join(changes)}")

        await session.commit()
        print(f"[DONE] 图鉴占位图新增/覆盖: {image_added} 条")


def main() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    main()
