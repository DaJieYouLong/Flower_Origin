#!/usr/bin/env python3
"""批量抓取图鉴多图 → gallery_dataset.json"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import sys
from datetime import UTC, datetime
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[2]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from sqlalchemy import select  # noqa: E402

from app.db.session import AsyncSessionLocal  # noqa: E402
from app.models.article import Article, ArticleStatus  # noqa: E402
from scripts.content_import.gallery import DEFAULT_GALLERY_SIZE, fetch_gallery_for_plant  # noqa: E402
from scripts.content_import.species_seed import SPECIES_SEED  # noqa: E402

OUTPUT_PATH = Path(__file__).parent / "output" / "gallery_dataset.json"
SEED_BY_SLUG = {s["slug"]: s for s in SPECIES_SEED}


async def load_targets(*, all_published: bool) -> list[dict]:
    if not all_published:
        return list(SPECIES_SEED)
    async with AsyncSessionLocal() as session:
        rows = await session.scalars(
            select(Article).where(Article.status == ArticleStatus.published).order_by(Article.slug),
        )
        targets: list[dict] = []
        for article in rows.all():
            seed = SEED_BY_SLUG.get(article.slug, {})
            targets.append(
                {
                    "slug": article.slug,
                    "title_zh": article.title_zh,
                    "scientific_name": article.scientific_name or seed.get("scientific_name"),
                    "wikipedia_zh": seed.get("wikipedia_zh") or article.title_zh,
                }
            )
        return targets


def run(*, all_published: bool = True, target_size: int = DEFAULT_GALLERY_SIZE, limit: int | None = None) -> Path:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    targets = asyncio.run(load_targets(all_published=all_published))
    if limit:
        targets = targets[:limit]

    galleries: dict[str, list[dict]] = {}
    errors: list[dict] = []

    for item in targets:
        slug = item["slug"]
        try:
            usage_key = None
            sci = item.get("scientific_name")
            if sci:
                from scripts.content_import.sources import gbif  # noqa: PLC0415

                match = gbif.match_species(sci)
                usage_key = match.get("usageKey")
            specs = fetch_gallery_for_plant(
                title_zh=item["title_zh"],
                scientific_name=sci,
                wikipedia_zh=item.get("wikipedia_zh"),
                gbif_usage_key=usage_key,
                target=target_size,
            )
            galleries[slug] = specs
            logging.info("%s → %d 张", slug, len(specs))
        except Exception as exc:  # noqa: BLE001
            logging.exception("失败 %s", slug)
            errors.append({"slug": slug, "error": str(exc)})

    payload = {
        "generated_at": datetime.now(UTC).isoformat(),
        "target_size": target_size,
        "count": len(galleries),
        "errors": errors,
        "galleries": galleries,
    }
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    logging.info("写入 %s", OUTPUT_PATH)
    return OUTPUT_PATH


def main() -> None:
    parser = argparse.ArgumentParser(description="抓取图鉴多图")
    parser.add_argument("--seed-only", action="store_true", help="仅 100 种种子清单")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--size", type=int, default=DEFAULT_GALLERY_SIZE, help="每种目标张数")
    args = parser.parse_args()
    run(all_published=not args.seed_only, target_size=args.size, limit=args.limit)


if __name__ == "__main__":
    main()
