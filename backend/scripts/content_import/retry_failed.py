#!/usr/bin/env python3
"""重试 pipeline 失败条目并合并到 scraped_100_dataset.json"""

from __future__ import annotations

import json
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[2]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from scripts.content_import.pipeline import DATASET_PATH, scrape_one  # noqa: E402

FAILED_SLUGS = ["yuegui", "tiexianlian", "loudoucai"]


def main() -> None:
    payload = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    by_slug = {a["slug"]: a for a in payload.get("articles", [])}
    images = payload.get("_images") or {}
    meta = payload.get("_meta_by_slug") or {}
    errors = payload.get("errors") or []

    from scripts.content_import.species_seed import SPECIES_SEED

    seed_by_slug = {s["slug"]: s for s in SPECIES_SEED}
    remaining_errors = [e for e in errors if e["seed"]["slug"] not in FAILED_SLUGS]

    for slug in FAILED_SLUGS:
        seed = seed_by_slug.get(slug)
        if not seed:
            continue
        try:
            article = scrape_one(seed)
            by_slug[slug] = {k: v for k, v in article.items() if not k.startswith("_")}
            if article.get("_image"):
                images[slug] = article["_image"]
            if article.get("_meta"):
                meta[slug] = article["_meta"]
            print(f"OK {slug}")
        except Exception as exc:  # noqa: BLE001
            remaining_errors.append({"seed": seed, "error": str(exc)})
            print(f"FAIL {slug}: {exc}")

    payload["articles"] = list(by_slug.values())
    payload["count"] = len(payload["articles"])
    payload["errors"] = remaining_errors
    payload["_images"] = images
    payload["_meta_by_slug"] = meta
    DATASET_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"merged → {payload['count']} articles, {len(remaining_errors)} errors")


if __name__ == "__main__":
    main()
