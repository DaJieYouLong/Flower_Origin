"""首页策展种子：5 条 published 条目 + home_featured_slots（对齐 frontend mock 数据）。"""

from __future__ import annotations

import asyncio
from pathlib import Path

from sqlalchemy import delete, select

from app.core.config import get_settings
from app.db.session import AsyncSessionLocal
from app.models.article import Article, ArticleStatus
from app.models.home_featured_slot import HomeFeaturedSlot
from app.services.storage.local import LocalStorageBackend

REPO_ROOT = Path(__file__).resolve().parents[2]
IMAGE_SRC_DIR = REPO_ROOT / "frontend" / "public" / "images" / "home-floriography"

HOME_ENTRIES = [
    {
        "slug": "leontopodium-alpinum-placeholder",
        "title_zh": "雪绒花",
        "summary_zh": "高山岩缝中的白色星点，象征坚韧与孤勇。",
        "body_zh": "雪绒花（*Leontopodium*）常生于高海拔岩缝与风口，是 alpine 景观中的标志性花卉之一。本文为首页策展配套条目，正文可在 Admin 条目管理中继续完善。",
        "scientific_name": "Leontopodium alpinum",
        "family_zh": "菊科",
        "genus_zh": "雪绒花属",
        "care": {
            "light": "喜散光，忌强烈直射",
            "temperature_note": "喜冷凉（15–20℃），忌炎热",
            "watering": "保持通风与适度湿润，忌积水",
        },
        "image_file": "edelweiss.webp",
        "sort_order": 0,
        "epigraph_zh": "在没有人看见的地方，也要为自己开一次花。",
        "floriography_zh": "珍贵的记忆、坚韧、孤勇。",
        "whisper_zh": "有些美，不必喧哗。它把整片高原的冷与光，都收进那一圈细密的绒毛里。",
        "persona_zh": (
            "我长在岩缝与风口的交界处，从不向谁证明存在感。"
            "绒毛是我的盔甲，也是我与世界保持距离的温柔边界——"
            "不是退缩，是在最严酷的环境里，仍然选择完整地存在。"
        ),
        "habit_whisper_zh": "喜冷凉与散光，怕热、怕晒；在十五到二十度的风里，它最自在。",
        "region_whisper_zh": "高原与北方：新疆、青海、甘肃……风大的地方，常有它的白色。",
        "cover_fallback_css": "linear-gradient(165deg, #f6fafc 0%, #eef5f6 42%, #e8f0ec 100%)",
        "cta_label_zh": "走进雪绒花的故事",
    },
    {
        "slug": "xu-wu-placeholder",
        "title_zh": "夕雾",
        "summary_zh": "细碎小花聚成雾，热烈思念与朦胧之美。",
        "body_zh": "夕雾（Gypsophila）由无数小花组成伞状花序，远看如雾。本文为首页策展配套条目。",
        "scientific_name": "Gypsophila paniculata",
        "family_zh": "石竹科",
        "genus_zh": "丝石竹属",
        "care": {
            "light": "全日照",
            "temperature_note": "喜温暖，不耐寒",
            "watering": "见干见湿",
        },
        "image_file": "gypsophila.webp",
        "sort_order": 1,
        "epigraph_zh": "热烈不必喊出来，也可以是一团安静的白雾。",
        "floriography_zh": "热烈思念、无限的爱、朦胧的美。",
        "whisper_zh": "千万朵小花聚成一片雾，远看轻，近看深——像把说不出口的话，都交给了风。",
        "persona_zh": (
            "我的名字里就有「雾」。我不抢第一束光，"
            "却能在最柔的色调里，替人把心事铺得很长很长。"
            "如果你也习惯把情绪收好，你会懂这种白。"
        ),
        "habit_whisper_zh": "爱温暖与全日照；怕冷，南方地栽，北方多半当作温柔的一季。",
        "region_whisper_zh": "四川、云南一带的阳光里，常见这一团「会呼吸的白」。",
        "cover_fallback_css": "linear-gradient(165deg, #faf8fc 0%, #f3f5fb 43%, #edf1f9 100%)",
        "cta_label_zh": "读读夕雾",
    },
    {
        "slug": "eranthis-placeholder",
        "title_zh": "菟葵",
        "summary_zh": "冬末春初低垂开放，花语直指沉静与内向。",
        "body_zh": "菟葵在寒风中低垂开放，花瓣半透明。本文为首页策展配套条目。",
        "scientific_name": "Eranthis hyemalis",
        "family_zh": "毛茛科",
        "genus_zh": "菟葵属",
        "care": {
            "light": "半阴至散射光",
            "temperature_note": "喜冷凉（10–12℃），不耐高温",
            "watering": "保持土壤微润",
        },
        "image_file": "eranthis.webp",
        "sort_order": 2,
        "epigraph_zh": "先向内开，再向世界开。",
        "floriography_zh": "冷静、沉静、内向。",
        "whisper_zh": "冬末的风还硬，它已低垂着头，把透明感留给自己，把春天留给后来。",
        "persona_zh": (
            "我不擅长占满整个舞台。"
            "半透明的花瓣像一层薄薄的窗——情绪在里，世界在外。"
            "内向不是缺席，是更清醒的自处。"
        ),
        "habit_whisper_zh": "喜十到十二度的冷凉；高温高湿，是它最大的敌人。",
        "region_whisper_zh": "东北林缘与阴处：辽宁、吉林一带，早春最先醒来的那几朵。",
        "cover_fallback_css": "linear-gradient(165deg, #fbfcf6 0%, #f6faeb 46%, #eff5e4 100%)",
        "cta_label_zh": "翻开菟葵",
    },
    {
        "slug": "nigella-placeholder",
        "title_zh": "黑种草",
        "summary_zh": "细雾般的苞叶包裹花朵，在谜团中保持自我。",
        "body_zh": "黑种草（Nigella）叶片与花朵常笼罩在细如云雾的苞叶中。本文为首页策展配套条目。",
        "scientific_name": "Nigella damascena",
        "family_zh": "毛茛科",
        "genus_zh": "黑种草属",
        "care": {
            "light": "全日照",
            "temperature_note": "喜冷凉，忌高温高湿",
            "watering": "排水良好，适度浇水",
        },
        "image_file": "nigella.webp",
        "sort_order": 3,
        "epigraph_zh": "在迷雾里，也要把心事理清楚。",
        "floriography_zh": "困惑、无尽的思念、清新的爱。",
        "whisper_zh": "苞叶像一层薄雾，把花藏进谜面里——纷乱之中，仍可以安静地生长。",
        "persona_zh": (
            "我的叶子和花朵都笼罩在细如云雾的苞叶中，仿佛在谜团中保持自我。"
            "有个别名叫「迷雾中的爱人」——在纷乱思绪中静静梳理内心，本身就是一种力量。"
        ),
        "habit_whisper_zh": "喜冷凉气候；忌闷热潮湿，黄河以北更易养好。",
        "region_whisper_zh": "西北与新疆：吐鲁番、哈密一带，常能见到它的蓝与紫。",
        "cover_fallback_css": "linear-gradient(165deg, #f7f8fb 0%, #f2f5fa 44%, #eceff7 100%)",
        "cta_label_zh": "遇见黑种草",
    },
    {
        "slug": "lunaria-placeholder",
        "title_zh": "银扇草",
        "summary_zh": "花谢后的银白果荚，如一轮满月。",
        "body_zh": "银扇草（Lunaria）最迷人之处常在花谢后的半透明银白果荚。本文为首页策展配套条目。",
        "scientific_name": "Lunaria annua",
        "family_zh": "十字花科",
        "genus_zh": "银扇草属",
        "care": {
            "light": "半日照",
            "temperature_note": "耐寒，怕热怕晒",
            "watering": "夏季置于凉爽通风处",
        },
        "image_file": "lunaria.webp",
        "sort_order": 4,
        "epigraph_zh": "褪去繁华之后，才看见银白色的满月。",
        "floriography_zh": "真诚、永不变、银白色的回忆。",
        "whisper_zh": "最动人的未必是盛开那一刻，而是花谢后那层珍珠光泽的薄膜。",
        "persona_zh": (
            "它最迷人的不是鲜花，而是花谢后留下的果荚。"
            "外皮脱落后，露出一层极薄、闪耀着珍珠光泽的银白色薄膜，如同一轮满月。"
            "生命核心的美，往往是在褪去一切外在繁华后，从内在空灵、坚韧地展现出来。"
        ),
        "habit_whisper_zh": "耐寒性强；怕热怕晒，南方度夏需通风遮阴。",
        "region_whisper_zh": "华东沿海：福建、江苏、台湾——夏凉处，它才肯留下银白。",
        "cover_fallback_css": "linear-gradient(165deg, #f8faf9 0%, #f1f7f6 43%, #ecf3f1 100%)",
        "cta_label_zh": "阅读银扇草",
    },
]


async def _ensure_cover_in_storage(settings, image_file: str) -> str:
    object_key = f"home/featured/{image_file}"
    src = IMAGE_SRC_DIR / image_file
    if not src.is_file():
        print(f"warn: image not found {src}, skip upload for {object_key}")
        return object_key

    storage = LocalStorageBackend(settings)
    data = src.read_bytes()
    await storage.put(object_key, data, "image/webp")
    return object_key


async def _upsert_article(session, spec: dict) -> Article:
    article = await session.scalar(select(Article).where(Article.slug == spec["slug"]))
    if article is None:
        article = Article(
            slug=spec["slug"],
            title_zh=spec["title_zh"],
            status=ArticleStatus.published,
        )
        session.add(article)
        await session.flush()
        print(f"seeded article slug={article.slug!r}")
    else:
        print(f"updated article slug={article.slug!r}")

    article.title_zh = spec["title_zh"]
    article.summary_zh = spec["summary_zh"]
    article.body_zh = spec["body_zh"]
    article.scientific_name = spec.get("scientific_name")
    article.family_zh = spec.get("family_zh")
    article.genus_zh = spec.get("genus_zh")
    article.care = spec.get("care", {})
    article.status = ArticleStatus.published
    return article


async def seed() -> None:
    settings = get_settings()
    async with AsyncSessionLocal() as session:
        await session.execute(delete(HomeFeaturedSlot))

        for spec in HOME_ENTRIES:
            article = await _upsert_article(session, spec)
            cover_key = await _ensure_cover_in_storage(settings, spec["image_file"])

            session.add(
                HomeFeaturedSlot(
                    article_id=article.id,
                    sort_order=spec["sort_order"],
                    is_enabled=True,
                    display_name_zh=spec["title_zh"],
                    epigraph_zh=spec["epigraph_zh"],
                    floriography_zh=spec["floriography_zh"],
                    whisper_zh=spec["whisper_zh"],
                    persona_zh=spec["persona_zh"],
                    habit_whisper_zh=spec["habit_whisper_zh"],
                    region_whisper_zh=spec["region_whisper_zh"],
                    cta_label_zh=spec["cta_label_zh"],
                    cover_object_key=cover_key,
                    cover_alt_zh=f"{spec['title_zh']} · 首页策展配图",
                    cover_fallback_css=spec["cover_fallback_css"],
                    cover_focal_point="center",
                ),
            )
            print(f"seeded home slot sort={spec['sort_order']} slug={spec['slug']!r}")

        await session.commit()
        print("seed_m_home_featured: done (5 slots)")


def main() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    main()
