"""中文维基 + Wikidata 结构化数据。"""

from __future__ import annotations

from typing import Any

from scripts.content_import.constants import clean_wiki_text
from scripts.content_import.http_client import get_json

SKIP_WIKI_SECTIONS = ("参考", "外部链接", "书目", "参见", "注释", "脚注", "延伸阅读", "相关条目")

# 维基章节标题 → 百科 Markdown 桶（与 wiki_body.BODY_SECTION_RULES 对齐）
WIKI_SECTION_MAP: list[tuple[str, tuple[str, ...]]] = [
    ("识别要点", ("形态", "特征", "描述", "生物学", "外观", "识别", "亚种", "变种", "分类学", "命名", "种类", "品种")),
    ("分布与生态", ("分布", "地理", "生态", "栖息", "原产", "环境", "发生", "产地", "生境")),
    ("栽培与应用", ("栽培", "种植", "繁殖", "应用", "用途", "经济", "利用", "烹饪", "药用", "园艺", "养护", "加工", "精油", "成分")),
    ("文化与象征", ("文化", "象征", "历史", "传说", "文学", "花语", "宗教", "民俗", "象征意义")),
    ("补充说明", ("毒性", "危害", "入侵", "保护", "相似", "区别", "备注", "其他")),
]


def fetch_wikipedia_zh(title: str, *, extended: bool = False) -> dict[str, Any]:
    params: dict[str, str | int] = {
        "action": "query",
        "format": "json",
        "prop": "extracts|pageprops|pageimages|info",
        "explaintext": "1",
        "piprop": "original|thumbnail",
        "pithumbsize": "800",
        "redirects": "1",
        "titles": title,
    }
    if extended:
        params["exintro"] = "0"
        params["exchars"] = "50000"
    else:
        params["exintro"] = "1"
    data = get_json(
        "https://zh.wikipedia.org/w/api.php",
        params=params,
    )
    pages = data.get("query", {}).get("pages", {})
    for page in pages.values():
        if int(page.get("pageid", -1)) < 0:
            continue
        return {
            "pageid": page.get("pageid"),
            "title": page.get("title"),
            "extract": page.get("extract") or "",
            "fullurl": page.get("fullurl"),
            "wikidata_id": (page.get("pageprops") or {}).get("wikibase_item"),
            "thumbnail": (page.get("thumbnail") or {}).get("source"),
            "original": (page.get("original") or {}).get("source"),
        }
    return {}


def _canonical_section(line: str) -> str | None:
    line = line.strip()
    for canonical, keys in WIKI_SECTION_MAP:
        if any(k in line for k in keys):
            return canonical
    return None


def fetch_wikipedia_sections(title: str) -> dict[str, str]:
    """按维基章节抓取正文，映射为百科 Markdown 桶。"""
    parse_data = get_json(
        "https://zh.wikipedia.org/w/api.php",
        params={
            "action": "parse",
            "format": "json",
            "page": title,
            "prop": "sections",
            "redirects": "1",
        },
    )
    if parse_data.get("error"):
        return {}

    sections = parse_data.get("parse", {}).get("sections") or []
    index_by_bucket: dict[str, list[str]] = {}
    for sec in sections:
        line = sec.get("line") or ""
        if any(s in line for s in SKIP_WIKI_SECTIONS):
            continue
        idx = sec.get("index")
        if not idx:
            continue
        canonical = _canonical_section(line) or "补充说明"
        index_by_bucket.setdefault(canonical, []).append(str(idx))

    bodies: dict[str, str] = {}
    for canonical, indices in index_by_bucket.items():
        data = get_json(
            "https://zh.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "format": "json",
                "prop": "extracts",
                "explaintext": "1",
                "exsectionformat": "plain",
                "exintro": "0",
                "exchars": "20000",
                "redirects": "1",
                "titles": title,
                "exsections": "|".join(indices[:5]),
            },
        )
        for page in (data.get("query") or {}).get("pages", {}).values():
            extract = clean_wiki_text(page.get("extract") or "")
            if extract:
                prev = bodies.get(canonical, "")
                merged = f"{prev}\n\n{extract}".strip() if prev else extract
                bodies[canonical] = merged[:3600]
    return bodies


def fetch_wikidata_labels(entity_id: str) -> dict[str, Any]:
    if not entity_id:
        return {}
    data = get_json(
        "https://www.wikidata.org/w/api.php",
        params={
            "action": "wbgetentities",
            "format": "json",
            "ids": entity_id,
            "props": "labels|claims",
            "languages": "zh|en",
        },
    )
    entity = (data.get("entities") or {}).get(entity_id) or {}
    labels = entity.get("labels") or {}
    claims = entity.get("claims") or {}
    scientific = None
    for claim in claims.get("P225", []):
        try:
            scientific = claim["mainsnak"]["datavalue"]["value"]
            break
        except (KeyError, TypeError):
            continue
    parent_ids: list[str] = []
    for claim in claims.get("P171", []):
        try:
            parent_ids.append(claim["mainsnak"]["datavalue"]["value"]["id"])
            break
        except (KeyError, TypeError):
            continue
    parents: dict[str, str] = {}
    if parent_ids:
        pdata = get_json(
            "https://www.wikidata.org/w/api.php",
            params={
                "action": "wbgetentities",
                "format": "json",
                "ids": "|".join(parent_ids[:3]),
                "props": "labels|claims",
                "languages": "zh|en",
            },
        )
        for pid, ent in (pdata.get("entities") or {}).items():
            zh = ((ent.get("labels") or {}).get("zh") or {}).get("value")
            en = ((ent.get("labels") or {}).get("en") or {}).get("value")
            rank = None
            for claim in (ent.get("claims") or {}).get("P105", []):
                try:
                    rank = claim["mainsnak"]["datavalue"]["value"]["id"]
                except (KeyError, TypeError):
                    continue
            parents[pid] = {"zh": zh, "en": en, "rank": rank}
    return {
        "label_zh": (labels.get("zh") or {}).get("value"),
        "label_en": (labels.get("en") or {}).get("value"),
        "scientific_name": scientific,
        "parents_raw": parents,
    }


def fetch_wikipedia_page_images(title: str, *, limit: int = 8) -> list[dict[str, Any]]:
    """维基条目内嵌图片（经 imageinfo 取 URL 与许可）。"""
    list_data = get_json(
        "https://zh.wikipedia.org/w/api.php",
        params={
            "action": "query",
            "format": "json",
            "titles": title,
            "prop": "images",
            "imlimit": str(min(limit * 2, 20)),
            "redirects": "1",
        },
    )
    pages = list_data.get("query", {}).get("pages", {})
    file_titles: list[str] = []
    page_url = None
    for page in pages.values():
        page_url = page.get("fullurl")
        for name in page.get("images") or []:
            t = name.get("title", "")
            if t.startswith("File:") and "icon" not in t.lower():
                file_titles.append(t)
    if not file_titles:
        return []

    specs: list[dict[str, Any]] = []
    chunk = "|".join(file_titles[: limit * 2])
    info_data = get_json(
        "https://zh.wikipedia.org/w/api.php",
        params={
            "action": "query",
            "format": "json",
            "titles": chunk,
            "prop": "imageinfo",
            "iiprop": "url|extmetadata|mime|size",
            "iiurlwidth": "1200",
        },
    )
    from scripts.content_import.sources.commons import _page_to_spec  # noqa: PLC0415

    for page in (info_data.get("query") or {}).get("pages", {}).values():
        spec = _page_to_spec(page, default_caption=title)
        if not spec:
            for info in page.get("imageinfo") or []:
                mime = str(info.get("mime") or "")
                if mime and mime not in {"image/jpeg", "image/png", "image/webp"}:
                    continue
                url = info.get("thumburl") or info.get("url")
                if not url:
                    continue
                spec = {
                    "url": url,
                    "source_url": page_url or url,
                    "license": "CC BY-SA 3.0",
                    "caption": title,
                    "mime": mime,
                }
                break
        if spec:
            if page_url and spec.get("source_url", "").startswith("https://commons"):
                spec["source_url"] = page_url
            specs.append(spec)
        if len(specs) >= limit:
            break
    return specs
