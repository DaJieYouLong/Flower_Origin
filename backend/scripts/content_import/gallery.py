"""为单种花卉聚合多源图鉴图（Commons + GBIF + 维基）。"""

from __future__ import annotations

import logging
from typing import Any

from scripts.content_import.constants import license_allowed, normalize_license
from scripts.content_import.sources import commons, gbif, wikipedia

DEFAULT_GALLERY_SIZE = 8


def _gbif_specs(usage_key: int | None, *, limit: int) -> list[dict[str, Any]]:
    if not usage_key:
        return []
    specs: list[dict[str, Any]] = []
    for item in gbif.media(usage_key, limit=limit):
        url = item.get("identifier")
        if not url:
            continue
        lic = normalize_license(item.get("license") or item.get("rights"))
        if not lic or not license_allowed(lic):
            continue
        specs.append(
            {
                "url": url,
                "source_url": url,
                "license": lic,
                "caption": item.get("title") or "GBIF",
                "mime": None,
            }
        )
    return specs


def _wiki_specs(wiki_title: str, *, limit: int) -> list[dict[str, Any]]:
    wiki = wikipedia.fetch_wikipedia_zh(wiki_title)
    specs: list[dict[str, Any]] = []
    for url_key in ("original", "thumbnail"):
        url = wiki.get(url_key)
        if url:
            specs.append(
                {
                    "url": url,
                    "source_url": wiki.get("fullurl") or url,
                    "license": "CC BY-SA 3.0",
                    "caption": wiki.get("title") or wiki_title,
                    "mime": None,
                }
            )
            break
    data = wikipedia.fetch_wikipedia_page_images(wiki_title, limit=limit)
    specs.extend(data)
    return specs


def fetch_gallery_for_plant(
    *,
    title_zh: str,
    scientific_name: str | None,
    wikipedia_zh: str | None = None,
    gbif_usage_key: int | None = None,
    target: int = DEFAULT_GALLERY_SIZE,
) -> list[dict[str, Any]]:
    """去重合并，返回最多 target 张可用图。"""
    merged: list[dict[str, Any]] = []
    seen: set[str] = set()

    def add_batch(batch: list[dict[str, Any]]) -> None:
        for spec in batch:
            url = spec.get("url")
            if not url or url in seen:
                continue
            seen.add(url)
            merged.append(spec)
            if len(merged) >= target:
                return

    queries: list[str] = []
    if scientific_name:
        parts = scientific_name.split()
        if len(parts) >= 2:
            queries.append(f"{parts[0]} {parts[1]}")
        queries.append(scientific_name)
    if title_zh:
        queries.append(title_zh)
    wiki_title = wikipedia_zh or title_zh

    add_batch(_wiki_specs(wiki_title, limit=target))
    if len(merged) < target:
        add_batch(_gbif_specs(gbif_usage_key, limit=target))
    for q in queries:
        if len(merged) >= target:
            break
        try:
            add_batch(commons.search_images(q, limit=target - len(merged) + 2))
        except Exception as exc:  # noqa: BLE001
            logging.warning("Commons 搜索失败 %s: %s", q, exc)

    if len(merged) < target and scientific_name:
        genus = scientific_name.split()[0]
        if genus not in queries:
            try:
                add_batch(commons.search_images(genus, limit=target - len(merged) + 2))
            except Exception as exc:  # noqa: BLE001
                logging.warning("Commons 属名搜索失败 %s: %s", genus, exc)

    return merged[:target]
