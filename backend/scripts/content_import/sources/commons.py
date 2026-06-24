"""Wikimedia Commons 图片搜索。"""

from __future__ import annotations

import re
from typing import Any

from scripts.content_import.constants import license_allowed, normalize_license
from scripts.content_import.http_client import get_json

_ALLOWED_MIME = frozenset({"image/jpeg", "image/png", "image/webp"})
_SKIP_NAME = re.compile(r"(icon|logo|map|diagram|chart|stamp|coat|qr|svg|drawing|illustration)", re.I)


def _parse_license(extmetadata: dict[str, Any]) -> str | None:
    for key in ("LicenseShortName", "UsageTerms", "License"):
        raw = (extmetadata.get(key) or {}).get("value")
        if raw:
            lic = normalize_license(raw.split("\n")[0][:120])
            if lic:
                return lic
    return None


def _page_to_spec(page: dict[str, Any], *, default_caption: str | None = None) -> dict[str, Any] | None:
    title = page.get("title", "")
    if _SKIP_NAME.search(title):
        return None
    for info in page.get("imageinfo") or []:
        mime = str(info.get("mime") or "")
        if mime and mime not in _ALLOWED_MIME:
            continue
        size = int(info.get("size") or 0)
        if size and size < 30_000:
            continue
        url = info.get("thumburl") or info.get("url")
        if not url:
            continue
        meta = info.get("extmetadata") or {}
        lic = _parse_license(meta)
        if not lic or not license_allowed(lic):
            continue
        source_page = f"https://commons.wikimedia.org/wiki/{title.replace(' ', '_')}"
        caption = (meta.get("ObjectName") or {}).get("value") or default_caption or title.replace("File:", "")
        caption = re.sub(r"<[^>]+>", "", caption)[:200]
        return {
            "url": url,
            "source_url": source_page,
            "license": lic,
            "caption": caption,
            "mime": mime,
        }
    return None


def search_images(query: str, *, limit: int = 10) -> list[dict[str, Any]]:
    if not query.strip():
        return []
    specs: list[dict[str, Any]] = []
    seen: set[str] = set()
    for search in (f'"{query}"', query):
        if len(specs) >= limit:
            break
        data = get_json(
            "https://commons.wikimedia.org/w/api.php",
            params={
                "action": "query",
                "format": "json",
                "generator": "search",
                "gsrsearch": search,
                "gsrlimit": str(min(limit * 2, 20)),
                "gsrnamespace": "6",
                "prop": "imageinfo",
                "iiprop": "url|extmetadata|mime|size",
                "iiurlwidth": "1600",
            },
        )
        for page in (data.get("query") or {}).get("pages", {}).values():
            spec = _page_to_spec(page, default_caption=query)
            if not spec or spec["url"] in seen:
                continue
            seen.add(spec["url"])
            specs.append(spec)
            if len(specs) >= limit:
                break
    return specs
