#!/usr/bin/env python3
"""多源抓取 → scraped_100_dataset.json。用法: cd backend && python -m scripts.content_import.pipeline"""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

# 允许从 backend/ 作为 cwd 运行
BACKEND_ROOT = Path(__file__).resolve().parents[2]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from scripts.content_import.constants import (  # noqa: E402
    build_morphology,
    clean_wiki_text,
    completeness_score,
    family_zh_from_latin,
    genus_zh_from_latin,
    infer_care,
    infer_phenology,
    infer_tag_slugs,
    infer_taxonomy,
    is_species_relevant_text,
    normalize_scientific_binomial,
    license_allowed,
    normalize_license,
)
from scripts.content_import.sources import gbif, wikipedia  # noqa: E402
from scripts.content_import.species_seed import SPECIES_SEED  # noqa: E402
from scripts.content_import.wiki_body import (  # noqa: E402
    PLACEHOLDER_PHRASE,
    TARGET_BODY_CHARS,
    build_encyclopedia_body,
    build_metadata_encyclopedia_body,
)
from scripts.content_import.wiki_resolve import resolve_wikipedia_with_sections  # noqa: E402

OUTPUT_DIR = Path(__file__).parent / "output"
DATASET_PATH = OUTPUT_DIR / "scraped_100_dataset.json"
LOG_PATH = OUTPUT_DIR / "scrape.log"
SEED_JSON_PATH = Path(__file__).parent / "species_seed_100.json"


def setup_logging() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.FileHandler(LOG_PATH, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )


def export_seed_json() -> None:
    SEED_JSON_PATH.write_text(
        json.dumps({"species": SPECIES_SEED}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def build_summary(extract: str, title_zh: str) -> str:
    intro = clean_wiki_text(extract)
    if not intro:
        return f"{title_zh}，常见观赏植物。"
    first_sentence = re.split(r"(?<=[。！？!?])", intro, maxsplit=1)[0].strip()
    if len(first_sentence) >= 40:
        return first_sentence[:220]
    return intro[:180]


def build_body(
    intro_extract: str,
    extended_extract: str | None,
    gbif_desc: str | None,
    *,
    section_bodies: dict[str, str] | None = None,
    scientific_name: str | None = None,
) -> str:
    return build_encyclopedia_body(
        intro_extract,
        extended_extract,
        gbif_desc,
        section_bodies=section_bodies,
        scientific_name=scientific_name,
    )


def pick_image(wiki: dict, gbif_media: list[dict]) -> dict | None:
    for url_key in ("original", "thumbnail"):
        url = wiki.get(url_key)
        if url:
            return {
                "url": url,
                "source_url": wiki.get("fullurl") or url,
                "license": "CC BY-SA 3.0",
                "caption": wiki.get("title"),
            }
    for item in gbif_media:
        url = item.get("identifier")
        if not url:
            continue
        lic = normalize_license(item.get("license") or item.get("rights"))
        if license_allowed(lic or ""):
            return {
                "url": url,
                "source_url": url,
                "license": lic or "CC BY 4.0",
                "caption": item.get("title"),
            }
    return None


def scrape_one(seed: dict) -> dict:
    title_zh = seed["title_zh"]
    sci = seed["scientific_name"]
    wiki_title = seed.get("wikipedia_zh") or title_zh
    slug = seed["slug"]

    logging.info("抓取 %s (%s)", title_zh, sci)
    gbif_match = gbif.match_species(sci)
    usage_key = gbif_match.get("usageKey")
    scientific_name = gbif_match.get("scientificName") or sci
    family_lat = gbif_match.get("family")
    genus_lat = gbif_match.get("genus")

    family_zh = family_zh_from_latin(family_lat)
    genus_zh = genus_zh_from_latin(genus_lat)
    aliases = gbif.chinese_vernaculars(usage_key) if usage_key else []
    aliases = [a for a in aliases if a != title_zh][:8]

    gbif_desc = None
    gbif_media: list[dict] = []
    if usage_key:
        descs = gbif.descriptions(usage_key)
        gbif_desc = gbif.pick_best_description(descs)
        gbif_media = gbif.media(usage_key)

    wiki, section_bodies = resolve_wikipedia_with_sections(
        title_zh,
        normalize_scientific_binomial(scientific_name),
    )
    extract = wiki.get("extract") or ""
    resolved_title = wiki.get("title") or wiki_title
    extended_wiki = (
        wikipedia.fetch_wikipedia_zh(resolved_title, extended=True) if resolved_title else {}
    )
    extended_extract = extended_wiki.get("extract") or extract
    species_wiki_text = extract or extended_extract
    if wiki.get("wikidata_id"):
        wd = wikipedia.fetch_wikidata_labels(wiki["wikidata_id"])
        if wd.get("scientific_name") and not scientific_name:
            scientific_name = wd["scientific_name"]

    gbif_for_infer = gbif_desc if is_species_relevant_text(gbif_desc or "", scientific_name) else None
    combined_text = f"{species_wiki_text}\n{gbif_for_infer or ''}"
    cultivation_text = section_bodies.get("栽培与应用", "")
    phenology = infer_phenology(combined_text)
    morphology = build_morphology(combined_text)
    care = infer_care(
        combined_text,
        gbif_desc=gbif_desc,
        habit=morphology.get("plant_habit"),
        cultivation_text=cultivation_text,
    )
    tag_slugs = infer_tag_slugs(care, morphology)

    class_zh, order_zh = infer_taxonomy(family_zh)
    summary = build_summary(extract or extended_extract, title_zh)
    gbif_for_body = gbif_desc if is_species_relevant_text(gbif_desc or "", scientific_name) else None
    body_zh = build_body(
        extract,
        extended_extract,
        gbif_for_body,
        section_bodies=section_bodies,
        scientific_name=scientific_name,
    )
    content_len = len(re.sub(r"[#\s>\-]", "", body_zh))
    if content_len < TARGET_BODY_CHARS or PLACEHOLDER_PHRASE in body_zh:
        body_zh = build_metadata_encyclopedia_body(
            title_zh=title_zh,
            scientific_name=scientific_name,
            family_zh=family_zh,
            genus_zh=genus_zh,
            class_zh=class_zh,
            order_zh=order_zh,
            aliases=aliases,
            morphology=morphology,
            phenology=phenology,
            care=care,
            wiki_extract=species_wiki_text,
        )
    if wiki.get("fullurl"):
        sources_wiki_url = wiki["fullurl"]
    else:
        sources_wiki_url = f"https://zh.wikipedia.org/wiki/{resolved_title or wiki_title}"
    image = pick_image(wiki, gbif_media)

    scraped_at = datetime.now(UTC).isoformat()
    sources = [
        {
            "source_id": "wikipedia_zh",
            "source_url": sources_wiki_url,
            "license": "CC BY-SA 3.0",
            "display_name": "中文维基百科",
            "scraped_at": scraped_at,
            "verified_by_admin": False,
        },
        {
            "source_id": "gbif",
            "source_url": f"https://www.gbif.org/species/{usage_key}" if usage_key else "https://www.gbif.org/",
            "license": "CC BY 4.0",
            "display_name": "GBIF",
            "scraped_at": scraped_at,
            "verified_by_admin": False,
        },
    ]
    if scientific_name:
        powo_slug = scientific_name.replace(" ", "_").replace("×", "x")
        sources.append(
            {
                "source_id": "powo",
                "source_url": f"https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:{powo_slug}",
                "license": "CC BY 4.0",
                "display_name": "Plants of the World Online",
                "scraped_at": scraped_at,
                "verified_by_admin": False,
            }
        )

    article = {
        "slug": slug,
        "title_zh": title_zh,
        "summary_zh": summary,
        "body_zh": body_zh,
        "scientific_name": scientific_name,
        "family_zh": family_zh,
        "genus_zh": genus_zh,
        "class_zh": class_zh,
        "order_zh": order_zh,
        "aliases": aliases,
        "tag_slugs": tag_slugs,
        "phenology": phenology,
        "morphology": morphology,
        "care": care,
        "sources": sources,
        "_image": image,
        "_meta": {
            "gbif_usage_key": usage_key,
            "wikipedia_title": wiki.get("title"),
            "completeness_score": 0.0,
        },
    }
    article["_meta"]["completeness_score"] = completeness_score(article)
    return article


def run(*, limit: int | None = None, only_short: int | None = None) -> Path:
    setup_logging()
    export_seed_json()
    seeds = SPECIES_SEED[: limit or len(SPECIES_SEED)]

    existing_payload: dict | None = None
    if only_short is not None and DATASET_PATH.is_file():
        existing_payload = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
        short_slugs = {
            a["slug"]
            for a in existing_payload.get("articles") or []
            if len(a.get("body_zh") or "") < only_short
        }
        seeds = [s for s in seeds if s["slug"] in short_slugs]
        logging.info("仅重抓正文较短条目：%d 种", len(seeds))
    articles: list[dict] = []
    errors: list[dict] = []

    for seed in seeds:
        try:
            articles.append(scrape_one(seed))
        except Exception as exc:  # noqa: BLE001 — 批量任务记录并继续
            logging.exception("失败 %s: %s", seed.get("title_zh"), exc)
            errors.append({"seed": seed, "error": str(exc)})

    payload = {
        "generated_at": datetime.now(UTC).isoformat(),
        "count": len(articles),
        "errors": errors,
        "articles": [{k: v for k, v in a.items() if not k.startswith("_")} for a in articles],
        "_images": {a["slug"]: a.get("_image") for a in articles if a.get("_image")},
        "_meta_by_slug": {a["slug"]: a.get("_meta") for a in articles},
    }
    if existing_payload and only_short is not None:
        by_slug = {a["slug"]: a for a in existing_payload.get("articles") or []}
        for article in payload["articles"]:
            by_slug[article["slug"]] = article
        payload["articles"] = list(by_slug.values())
        payload["count"] = len(payload["articles"])
        payload["_images"] = {
            **(existing_payload.get("_images") or {}),
            **payload["_images"],
        }
        payload["_meta_by_slug"] = {
            **(existing_payload.get("_meta_by_slug") or {}),
            **payload["_meta_by_slug"],
        }
        payload["errors"] = (existing_payload.get("errors") or []) + errors
    DATASET_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    logging.info("完成：%d 条成功，%d 条失败 → %s", len(articles), len(errors), DATASET_PATH)
    return DATASET_PATH


def main() -> None:
    parser = argparse.ArgumentParser(description="抓取花卉数据到中间 JSON")
    parser.add_argument("--limit", type=int, default=None, help="限制条数（默认全部 100）")
    parser.add_argument(
        "--only-short",
        type=int,
        default=None,
        metavar="CHARS",
        help="仅重抓现有 JSON 中 body_zh 短于该字数的条目并合并回数据集",
    )
    args = parser.parse_args()
    run(limit=args.limit, only_short=args.only_short)


if __name__ == "__main__":
    main()
