#!/usr/bin/env python3
"""用最新 infer_care 规则刷新 scraped JSON 中的 care 字段（无需重新抓取维基）。"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[2]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from scripts.content_import.constants import infer_care, is_care_aggregator_blob, strip_markdown  # noqa: E402

DATASET = Path(__file__).parent / "output" / "scraped_100_dataset.json"

# 合成百科正文里的「栽培与应用」整段是 care 字段拼接，不可再喂回 infer_care
SKIP_SECTIONS = frozenset({"栽培与应用", "补充说明"})


def _sections_for_care(body: str) -> str:
    if not body.strip():
        return ""
    chunks: list[str] = []
    for match in re.finditer(r"## ([^\n]+)\s*\n\n([\s\S]*?)(?=\n## |\n> |$)", body):
        title = match.group(1).strip()
        if title in SKIP_SECTIONS:
            continue
        content = strip_markdown(match.group(2))
        if content and not is_care_aggregator_blob(content):
            chunks.append(content)
    return "\n".join(chunks)


def _cultivation_from_body(body: str) -> str:
    match = re.search(r"## 栽培与应用\s*\n\n([\s\S]*?)(?=\n## |\n> |$)", body)
    if not match:
        return ""
    content = strip_markdown(match.group(1))
    if is_care_aggregator_blob(content):
        return ""
    return content


def main() -> None:
    payload = json.loads(DATASET.read_text(encoding="utf-8"))
    for article in payload.get("articles") or []:
        body = article.get("body_zh") or ""
        summary = article.get("summary_zh") or ""
        morphology = article.get("morphology") or {}
        wiki_bits = _sections_for_care(body)
        combined = strip_markdown(f"{summary}\n{wiki_bits}".strip())
        cultivation = _cultivation_from_body(body)
        article["care"] = infer_care(
            combined,
            habit=morphology.get("plant_habit"),
            cultivation_text=cultivation,
        )
    DATASET.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已刷新 {len(payload.get('articles') or [])} 条 care → {DATASET}")


if __name__ == "__main__":
    main()
