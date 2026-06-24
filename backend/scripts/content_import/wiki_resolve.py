"""中文维基标题解析：搜索、消歧义过滤、学名匹配。"""

from __future__ import annotations

import re

from scripts.content_import.constants import normalize_scientific_binomial
from scripts.content_import.http_client import get_json
from scripts.content_import.sources.wikipedia import fetch_wikipedia_sections, fetch_wikipedia_zh

DISAMBIG_PATTERNS = (
    "可以指",
    "可能是指",
    "可能指",
    "可以指：",
    "可能是指：",
    "消歧义",
)


def search_wikipedia_zh(query: str, *, limit: int = 6) -> list[str]:
    if not query.strip():
        return []
    data = get_json(
        "https://zh.wikipedia.org/w/api.php",
        params={
            "action": "query",
            "format": "json",
            "list": "search",
            "srsearch": query,
            "srlimit": str(limit),
            "srnamespace": "0",
        },
    )
    return [item["title"] for item in (data.get("query") or {}).get("search") or [] if item.get("title")]


def is_disambiguation(extract: str) -> bool:
    text = (extract or "").strip()
    if not text:
        return True
    head = text[:280]
    if any(p in head for p in DISAMBIG_PATTERNS):
        return True
    # 短条目且出现多个「、」列举项，多为消歧义
    if len(text) < 320 and head.count("、") >= 4 and "学名" not in head:
        return True
    return False


def is_garbage_extract(extract: str) -> bool:
    text = (extract or "").strip()
    if len(text) < 8:
        return True
    if re.fullmatch(r"[A-Za-z0-9\s\.\-\(\),]+", text):
        return True
    if re.fullmatch(r"(herb|shrub|tree|vine|Cultivada)", text, re.I):
        return True
    if re.match(r"^\d+\s*-\s*\d+\s*msnm", text, re.I):
        return True
    return False


def extract_primary_binomial(extract: str) -> str | None:
    match = re.search(r"[（(](?:學名|学名)[：:]\s*([A-Z][a-z]+(?:\s+[a-z]+)+)", extract)
    if not match:
        return None
    return match.group(1).replace("×", " ").strip()


def wikidata_zh_title_from_scientific(scientific_name: str) -> str | None:
    if not scientific_name.strip():
        return None
    search = get_json(
        "https://www.wikidata.org/w/api.php",
        params={
            "action": "wbsearchentities",
            "format": "json",
            "language": "zh",
            "search": scientific_name,
            "limit": "3",
            "type": "item",
        },
    )
    entity_ids = [item["id"] for item in search.get("search") or [] if item.get("id")]
    if not entity_ids:
        return None
    entities = get_json(
        "https://www.wikidata.org/w/api.php",
        params={
            "action": "wbgetentities",
            "format": "json",
            "ids": "|".join(entity_ids[:3]),
            "props": "sitelinks|claims",
        },
    ).get("entities") or {}
    genus = scientific_name.split()[0]
    species = scientific_name.split()[-1]
    for ent in entities.values():
        for claim in (ent.get("claims") or {}).get("P225", []):
            try:
                val = claim["mainsnak"]["datavalue"]["value"]
            except (KeyError, TypeError):
                continue
            if species in val and genus in val:
                zh = ((ent.get("sitelinks") or {}).get("zhwiki") or {}).get("title")
                if zh:
                    return zh.replace("_", " ")
    return None


def score_wikipedia_page(page: dict, *, title_zh: str, scientific_name: str) -> int:
    extract = page.get("extract") or ""
    page_title = page.get("title") or ""
    sci = scientific_name or ""
    sci_norm = sci.replace("×", " ").strip() if sci else ""
    if is_disambiguation(extract) or is_garbage_extract(extract):
        return -10_000
    sci_norm = normalize_scientific_binomial(sci)
    primary = extract_primary_binomial(extract)
    if primary and sci_norm and normalize_scientific_binomial(primary) != sci_norm:
        return -10_000
    score = min(len(extract), 4000)
    parts = sci.split()
    genus = parts[0] if parts else ""
    species_ep = parts[-1] if len(parts) > 1 else ""
    if sci and sci in extract:
        score += 800
    elif genus and species_ep and genus in extract and species_ep in extract:
        score += 600
    elif genus and genus in extract:
        score += 180
    elif species_ep and species_ep in extract:
        score += 220
    else:
        score -= 400
    if title_zh and title_zh == page_title:
        score += 300
    elif title_zh and title_zh in page_title:
        score += 180
    elif title_zh and len(title_zh) >= 2 and title_zh[:2] in page_title:
        score += 80
    else:
        score -= 120
    if "学名" in extract or "科" in extract:
        score += 40
    if page_title.endswith("属") or page_title.endswith("科"):
        score -= 450
    return score


def resolve_wikipedia_zh(title_zh: str, scientific_name: str) -> dict:
    """返回最佳中文维基页面（含 extract / title / wikidata_id）。"""
    wd_title = wikidata_zh_title_from_scientific(scientific_name)
    if wd_title:
        page = fetch_wikipedia_zh(wd_title)
        extract = page.get("extract") or ""
        if extract and not is_disambiguation(extract) and not is_garbage_extract(extract):
            primary = extract_primary_binomial(extract)
            sci_norm = normalize_scientific_binomial(scientific_name)
            if not primary or normalize_scientific_binomial(primary) == sci_norm:
                return page

    queries: list[str] = []
    binomial = normalize_scientific_binomial(scientific_name)
    if binomial:
        queries.append(binomial)
    if wd_title:
        queries.append(wd_title)
    for q in (
        scientific_name,
        title_zh,
        f"{title_zh} (植物)",
        f"{title_zh} (花卉)",
    ):
        q = q.strip()
        if q and q not in queries:
            queries.append(q)

    seen: set[str] = set()
    candidates: list[tuple[int, dict]] = []

    def consider(title: str) -> None:
        if not title or title in seen:
            return
        seen.add(title)
        page = fetch_wikipedia_zh(title)
        if not page.get("extract"):
            return
        score = score_wikipedia_page(page, title_zh=title_zh, scientific_name=scientific_name)
        candidates.append((score, page))

    for query in queries:
        consider(query)
        for hit in search_wikipedia_zh(query):
            consider(hit)

    if not candidates:
        return {}
    # 学名完全命中优先
    if scientific_name:
        exact = [
            item
            for item in candidates
            if scientific_name in (item[1].get("extract") or "")
            or scientific_name.replace("×", " ") in (item[1].get("extract") or "")
        ]
        if exact:
            return max(exact, key=lambda item: item[0])[1]
    return max(candidates, key=lambda item: item[0])[1]


def resolve_wikipedia_with_sections(
    title_zh: str,
    scientific_name: str,
) -> tuple[dict, dict[str, str]]:
    page = resolve_wikipedia_zh(title_zh, scientific_name)
    if not page.get("title"):
        return page, {}
    sections = fetch_wikipedia_sections(page["title"])
    return page, sections
