"""GBIF Species API 封装。"""

from __future__ import annotations

from typing import Any

from scripts.content_import.http_client import get_json


def match_species(scientific_name: str) -> dict[str, Any]:
    data = get_json(
        "https://api.gbif.org/v1/species/match",
        params={"name": scientific_name, "kingdom": "Plantae", "verbose": "true"},
    )
    return data if isinstance(data, dict) else {}


def vernacular_names(usage_key: int) -> list[dict[str, Any]]:
    data = get_json(f"https://api.gbif.org/v1/species/{usage_key}/vernacularNames")
    return data.get("results", []) if isinstance(data, dict) else []


def descriptions(usage_key: int) -> list[dict[str, Any]]:
    data = get_json(f"https://api.gbif.org/v1/species/{usage_key}/descriptions")
    return data.get("results", []) if isinstance(data, dict) else []


def pick_best_description(results: list[dict[str, Any]]) -> str | None:
    """选取最长、最有信息量的描述，过滤 herb / 海拔等垃圾字段。"""
    import re

    garbage = re.compile(
        r"^(herb|shrub|tree|vine|Cultivada|\d+\s*-\s*\d+\s*msnm|temperate Asia|WGSRPD)",
        re.I,
    )
    best: str | None = None
    best_score = 0
    for item in results:
        desc = str(item.get("description") or "").strip()
        if len(desc) < 24 or garbage.match(desc):
            continue
        score = len(desc)
        if re.search(r"[\u4e00-\u9fff]", desc):
            score += 800
        if re.search(r"[。；.]", desc):
            score += 100
        if score > best_score:
            best_score = score
            best = desc
    return best


def media(usage_key: int, *, limit: int = 5) -> list[dict[str, Any]]:
    data = get_json(
        f"https://api.gbif.org/v1/species/{usage_key}/media",
        params={"limit": str(limit)},
    )
    return data.get("results", []) if isinstance(data, dict) else []


def chinese_vernaculars(usage_key: int) -> list[str]:
    names: list[str] = []
    for item in vernacular_names(usage_key):
        lang = str(item.get("language") or "").lower()
        if lang in ("zho", "zh", "cmn", "chi"):
            vern = str(item.get("vernacularName") or "").strip()
            if vern and vern not in names:
                names.append(vern)
    return names
