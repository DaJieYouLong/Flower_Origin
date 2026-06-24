"""维基正文分段 → 百科 Markdown。"""

from __future__ import annotations

import re

from scripts.content_import.constants import clean_wiki_text, is_species_relevant_text

# (Markdown 标题, 句子匹配关键词) — 越具体的章节越靠前，避免被「识别要点」吞掉
BODY_SECTION_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("文化与象征", ("文化", "象征", "传说", "花语", "诗词", "寓意", "历史", "命名", "神话", "宗教", "国花", "市花")),
    ("栽培与应用", ("栽培", "种植", "园林", "观赏", "药用", "食用", "用途", "应用", "繁殖", "扦插", "播种", "盆景", "切花", "温室", "露地", "盆栽", "泡茶", "调味")),
    ("分布与生态", ("分布", "原产", "产于", "生长于", "栖息", "遍布", "引种", "归化", "产地", "温带", "热带", "亚热带", "我国", "中国")),
    ("识别要点", ("形态", "特征", "识别", "描述", "高达", "高可达", "叶片", "叶子", "花朵", "花冠", "茎", "根", "树皮", "鳞茎", "双子叶", "多年生", "一年生", "灌木", "乔木", "草本", "藤本", "对生", "锯齿")),
    ("补充说明", ("毒性", "区别", "相似", "入侵", "保护", "备注", "其他", "亚种", "品种")),
]

MIN_SECTION_CHARS = 24
TARGET_BODY_CHARS = 800
MAX_SECTION_CHARS = 2800
PLACEHOLDER_PHRASE = "是常见观赏植物，详见条目来源"


def split_sentences(text: str) -> list[str]:
    cleaned = clean_wiki_text(text)
    if not cleaned:
        return []
    parts = re.split(r"(?<=[。！？!?])", cleaned)
    return [p.strip() for p in parts if len(p.strip()) >= 12]


def bucket_sentences(sentences: list[str]) -> dict[str, list[str]]:
    buckets: dict[str, list[str]] = {title: [] for title, _ in BODY_SECTION_RULES}
    overflow: list[str] = []
    used: set[str] = set()

    for sentence in sentences:
        if sentence in used:
            continue
        matched_title: str | None = None
        for title, keys in BODY_SECTION_RULES:
            if any(k in sentence for k in keys):
                matched_title = title
                break
        if matched_title:
            buckets[matched_title].append(sentence)
        else:
            overflow.append(sentence)
        used.add(sentence)

    # 首段未分类句子归入「识别要点」
    identity = buckets["识别要点"]
    for sentence in overflow[:6]:
        if sentence not in identity:
            identity.append(sentence)
    for sentence in overflow[6:]:
        buckets["栽培与应用"].append(sentence)

    return buckets


def _join_bucket(sentences: list[str], *, max_chars: int = 1200) -> str:
    if not sentences:
        return ""
    text = ""
    for sentence in sentences:
        candidate = f"{text}{sentence}" if not text else f"{text} {sentence}"
        if len(candidate) > max_chars:
            break
        text = candidate
    return text.strip()


def _dedupe_sections(sections: list[tuple[str, str]]) -> list[tuple[str, str]]:
    seen: set[str] = set()
    out: list[tuple[str, str]] = []
    for title, content in sections:
        key = re.sub(r"\s+", "", content)
        if key in seen or PLACEHOLDER_PHRASE in content:
            continue
        seen.add(key)
        out.append((title, content))
    return out


def build_metadata_encyclopedia_body(
    *,
    title_zh: str,
    scientific_name: str | None,
    family_zh: str | None,
    genus_zh: str | None,
    class_zh: str | None,
    order_zh: str | None,
    aliases: list[str],
    morphology: dict,
    phenology: dict,
    care: dict,
    wiki_extract: str,
) -> str:
    """维基/G BIF 过短时，用已抓取结构化字段合成可读中文百科段落。"""
    sections: list[tuple[str, str]] = []

    taxa_parts: list[str] = []
    if scientific_name:
        taxa_parts.append(f"**{title_zh}**（学名：*{scientific_name}*）")
    else:
        taxa_parts.append(f"**{title_zh}**")
    if family_zh and genus_zh:
        taxa_parts.append(f"在分类上属于{class_zh or '被子植物'}、{order_zh or ''}、{family_zh}{genus_zh}".replace("、、", "、"))
    habit = morphology.get("plant_habit")
    inflor = morphology.get("inflorescence_type")
    symmetry = morphology.get("flower_symmetry")
    colors = morphology.get("flower_colors") or []
    if habit:
        taxa_parts.append(f"生活型为{habit}")
    if inflor and inflor != "单生":
        taxa_parts.append(f"花序类型常见为{inflor}")
    if symmetry:
        taxa_parts.append(f"花部对称性多为{symmetry}")
    if colors:
        taxa_parts.append(f"花色常见{'、'.join(colors[:4])}")
    wiki_bit = clean_wiki_text(wiki_extract)
    if (
        wiki_bit
        and PLACEHOLDER_PHRASE not in wiki_bit
        and len(wiki_bit) >= 16
        and (not scientific_name or scientific_name.split()[-1] in wiki_bit or scientific_name.split()[0] in wiki_bit)
    ):
        taxa_parts.append(wiki_bit)
    if aliases:
        taxa_parts.append(f"常见别名包括{'、'.join(aliases[:6])}")
    if taxa_parts:
        sections.append(("识别要点", "。".join(taxa_parts) + "。"))

    dist = (care.get("distribution_note") or "").strip()
    if dist:
        sections.append(("分布与生态", dist))

    bloom_tags = phenology.get("bloom_season_tags") or []
    start_m = phenology.get("bloom_month_start")
    end_m = phenology.get("bloom_month_end")
    pheno_bits: list[str] = []
    if bloom_tags:
        pheno_bits.append(f"花期多集中在{'、'.join(bloom_tags)}季")
    if start_m and end_m:
        pheno_bits.append(f"常见开放月份约为{start_m}月至{end_m}月")
    if pheno_bits:
        eco = sections[-1][1] if sections and sections[-1][0] == "分布与生态" else ""
        extra = "。".join(pheno_bits) + "。"
        if eco:
            sections[-1] = ("分布与生态", f"{eco} {extra}".strip())
        else:
            sections.append(("分布与生态", extra))

    cult_bits: list[str] = []
    for label, key in (
        ("光照", "light"),
        ("浇水", "watering"),
        ("基质", "soil"),
        ("繁殖", "propagation_note"),
        ("越冬越夏", "ventilation_note"),
    ):
        val = (care.get(key) or "").strip()
        if val:
            cult_bits.append(f"{label}：{val}")
    fert = (care.get("fertilizer_note") or "").strip()
    if fert:
        cult_bits.append(f"施肥：{fert}")
    if cult_bits:
        sections.append(("栽培与应用", "；".join(cult_bits) + "。"))

    tox = (care.get("toxicity_note") or "").strip()
    pest = (care.get("pest_disease_note") or "").strip()
    if tox or pest:
        sections.append(("补充说明", "；".join(x for x in (tox, pest) if x)))

    sections = _dedupe_sections(sections)
    if not sections:
        return ""

    md_parts = [f"## {title}\n\n{content}\n" for title, content in sections]
    md_parts.append(
        "> 本文部分内容由开放数据源整理，详见条目来源链接；"
        "养护信息仅供参考，不构成专业植保或医疗建议。\n"
    )
    return "\n".join(md_parts)


def build_encyclopedia_body(
    intro_extract: str,
    extended_extract: str | None,
    gbif_desc: str | None,
    *,
    section_bodies: dict[str, str] | None = None,
    scientific_name: str | None = None,
) -> str:
    sections: list[tuple[str, str]] = []

    if section_bodies:
        for title, _keys in BODY_SECTION_RULES:
            body = (section_bodies.get(title) or "").strip()
            if len(body) >= MIN_SECTION_CHARS:
                sections.append((title, body[:MAX_SECTION_CHARS]))

    intro = clean_wiki_text(intro_extract)
    extended = clean_wiki_text(extended_extract or "")
    gbif = clean_wiki_text(gbif_desc or "")

    merged = extended if len(extended) > len(intro) + 80 else intro
    if gbif and gbif not in merged and is_species_relevant_text(gbif, scientific_name):
        merged = f"{merged} {gbif}".strip()
    if not merged and intro:
        merged = intro

    # 维基分节内容不足时，用 intro/extended 句子分桶补全
    if len(sections) < 2 and merged:
        sentences = split_sentences(merged)
        if not sentences and merged:
            sentences = [merged[:800]]
        buckets = bucket_sentences(sentences)
        for title, _keys in BODY_SECTION_RULES:
            if any(s[0] == title for s in sections):
                continue
            body = _join_bucket(buckets[title], max_chars=1400)
            if len(body) >= MIN_SECTION_CHARS:
                sections.append((title, body))

    # 首段 intro 可补「识别要点」
    if merged and (not sections or sections[0][0] != "识别要点"):
        intro_part = intro[:900] if intro else merged[:900]
        if len(intro_part) >= MIN_SECTION_CHARS:
            if sections and sections[0][0] == "识别要点":
                sections[0] = ("识别要点", f"{intro_part}\n\n{sections[0][1]}"[:MAX_SECTION_CHARS])
            elif not any(t == "识别要点" for t, _ in sections):
                sections.insert(0, ("识别要点", intro_part))

    if len(sections) <= 1 and len(merged) > 400:
        cut = merged.find("。", 320)
        if cut == -1:
            cut = min(500, len(merged) // 2)
        part1 = merged[: cut + 1].strip()
        part2 = merged[cut + 1 :].strip()
        sections = [("识别要点", part1[:MAX_SECTION_CHARS])]
        if len(part2) >= MIN_SECTION_CHARS:
            sections.append(("栽培与应用", part2[:MAX_SECTION_CHARS]))

    if not sections:
        if not merged:
            return ""
        sections = [("识别要点", merged[:MAX_SECTION_CHARS])]

    sections = _dedupe_sections(sections)

    if not sections:
        return ""

    md_parts = [f"## {title}\n\n{content}\n" for title, content in sections]
    md_parts.append(
        "> 本文部分内容由开放数据源整理，详见条目来源链接；"
        "养护信息仅供参考，不构成专业植保或医疗建议。\n"
    )
    return "\n".join(md_parts)
