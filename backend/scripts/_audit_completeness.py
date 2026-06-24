import asyncio

from sqlalchemy import text

from app.db.session import AsyncSessionLocal


async def main() -> None:
    async with AsyncSessionLocal() as session:
        row = (await session.execute(text("""
        WITH pub AS (
          SELECT a.*,
                 (SELECT COUNT(*) FROM article_images i WHERE i.article_id = a.id) AS img_count,
                 (SELECT COUNT(*) FROM article_tags t WHERE t.article_id = a.id) AS tag_count
          FROM articles a WHERE status = 'published'
        )
        SELECT
          COUNT(*) AS total,
          COUNT(*) FILTER (WHERE class_zh IS NOT NULL AND class_zh <> '') AS has_class,
          COUNT(*) FILTER (WHERE order_zh IS NOT NULL AND order_zh <> '') AS has_order,
          COUNT(*) FILTER (WHERE family_zh IS NOT NULL AND family_zh <> '') AS has_family,
          COUNT(*) FILTER (WHERE genus_zh IS NOT NULL AND genus_zh <> '') AS has_genus,
          COUNT(*) FILTER (WHERE img_count > 0) AS has_images,
          COUNT(*) FILTER (WHERE tag_count > 0) AS has_tags,
          COUNT(*) FILTER (WHERE phenology->>'bloom_month_start' IS NOT NULL) AS has_bloom_start,
          COUNT(*) FILTER (WHERE jsonb_array_length(COALESCE(phenology->'bloom_season_tags','[]'::jsonb)) > 0) AS has_season_tags,
          COUNT(*) FILTER (WHERE morphology->>'plant_habit' IS NOT NULL) AS has_plant_habit,
          COUNT(*) FILTER (WHERE morphology->>'leaf_texture' IS NOT NULL) AS has_leaf_texture,
          COUNT(*) FILTER (WHERE morphology->>'leaf_persistence' IS NOT NULL) AS has_leaf_persistence,
          COUNT(*) FILTER (WHERE jsonb_array_length(COALESCE(morphology->'display_roles','[]'::jsonb)) > 0) AS has_display_roles,
          COUNT(*) FILTER (WHERE jsonb_array_length(COALESCE(morphology->'flower_colors','[]'::jsonb)) > 0) AS has_flower_colors,
          COUNT(*) FILTER (WHERE care->>'light' IS NOT NULL) AS has_care_light,
          COUNT(*) FILTER (WHERE jsonb_array_length(COALESCE(sources,'[]'::jsonb)) > 0) AS has_sources
        FROM pub;
        """))).one()
        total = row.total
        print(f"已发布 {total} 条 — 字段覆盖率:")
        for name, n in [
            ("纲", row.has_class), ("目", row.has_order), ("科", row.has_family), ("属", row.has_genus),
            ("图鉴图", row.has_images), ("标签", row.has_tags),
            ("花期月", row.has_bloom_start), ("季节标签", row.has_season_tags),
            ("生活型", row.has_plant_habit), ("叶质", row.has_leaf_texture),
            ("落叶性", row.has_leaf_persistence), ("观赏类型", row.has_display_roles),
            ("花色", row.has_flower_colors), ("养护light", row.has_care_light), ("来源", row.has_sources),
        ]:
            print(f"  {name}: {n}/{total} ({100*n/total:.0f}%)")


if __name__ == "__main__":
    asyncio.run(main())
