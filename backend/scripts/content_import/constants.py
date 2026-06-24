"""科属中英映射、枚举清洗、slug 生成。"""

from __future__ import annotations

import re

from app.core.botanical_enums import (
    BLOOM_SEASON_TAGS,
    FLOWER_COLORS,
    FLOWER_SYMMETRY,
    INFLORESCENCE_TYPE,
    LEAF_PHYLOTAXY,
    LEAF_SHAPE_SIMPLE,
    PLANT_HABIT,
)

# 与 seed_backfill_complete.FAMILY_TAXONOMY 同步扩展
FAMILY_ZH: dict[str, str] = {
    "Nymphaeaceae": "睡莲科",
    "Nelumbonaceae": "莲科",
    "Rosaceae": "蔷薇科",
    "Asteraceae": "菊科",
    "Lamiaceae": "唇形科",
    "Asparagaceae": "天门冬科",
    "Liliaceae": "百合科",
    "Amaryllidaceae": "石蒜科",
    "Orchidaceae": "兰科",
    "Oleaceae": "木犀科",
    "Paeoniaceae": "芍药科",
    "Solanaceae": "茄科",
    "Ranunculaceae": "毛茛科",
    "Apocynaceae": "夹竹桃科",
    "Hydrangeaceae": "绣球科",
    "Caprifoliaceae": "忍冬科",
    "Balsaminaceae": "凤仙花科",
    "Violaceae": "堇菜科",
    "Oxalidaceae": "酢浆草科",
    "Asclepiadaceae": "萝藦科",
    "Magnoliaceae": "木兰科",
    "Cactaceae": "仙人掌科",
    "Araliaceae": "五加科",
    "Primulaceae": "报春花科",
    "Convolvulaceae": "旋花科",
    "Berberidaceae": "南天竹科",
    "Arecaceae": "棕榈科",
    "Poaceae": "禾本科",
    "Alismataceae": "泽泻科",
    "Iridaceae": "鸢尾科",
    "Dioscoreaceae": "薯蓣科",
    "Fabaceae": "豆科",
    "Malvaceae": "锦葵科",
    "Papaveraceae": "罂粟科",
    "Rubiaceae": "茜草科",
    "Lauraceae": "樟科",
    "Marantaceae": "竹芋科",
    "Caryophyllaceae": "石竹科",
    "Brassicaceae": "十字花科",
    "Campanulaceae": "桔梗科",
    "Verbenaceae": "马鞭草科",
    "Commelinaceae": "鸭跖草科",
    "Boraginaceae": "紫草科",
    "Araceae": "天南星科",
    "Cannaceae": "美人蕉科",
    "Myrtaceae": "桃金娘科",
    "Ericaceae": "杜鹃花科",
    "Crassulaceae": "景天科",
    "Scrophulariaceae": "玄参科",
    "Plumbaginaceae": "白花丹科",
    "Gentianaceae": "龙胆科",
    "Nyctaginaceae": "紫茉莉科",
    "Asphodelaceae": "阿福花科",
    "Polygonaceae": "蓼科",
    "Pinaceae": "松科",
    "Cupressaceae": "柏科",
    "Moraceae": "桑科",
    "Ulmaceae": "榆科",
    "Salicaceae": "杨柳科",
    "Betulaceae": "桦木科",
    "Fagaceae": "壳斗科",
    "Juglandaceae": "胡桃科",
    "Sapindaceae": "无患子科",
    "Anacardiaceae": "漆树科",
    "Rutaceae": "芸香科",
    "Apiaceae": "伞形科",
    "Cucurbitaceae": "葫芦科",
    "Passifloraceae": "西番莲科",
    "Onagraceae": "柳叶菜科",
    "Lythraceae": "千屈菜科",
    "Thymelaeaceae": "瑞香科",
    "Euphorbiaceae": "大戟科",
    "Phyllanthaceae": "叶下珠科",
    "Zingiberaceae": "姜科",
    "Musaceae": "芭蕉科",
    "Pontederiaceae": "雨久花科",
}

GENUS_ZH_HINTS: dict[str, str] = {
    "Nelumbo": "莲属",
    "Prunus": "李属",
    "Rosa": "蔷薇属",
    "Paeonia": "芍药属",
    "Narcissus": "水仙属",
    "Chrysanthemum": "菊属",
    "Cymbidium": "兰属",
    "Osmanthus": "木犀属",
    "Lilium": "百合属",
    "Tulipa": "郁金香属",
    "Clivia": "君子兰属",
    "Gladiolus": "唐菖蒲属",
    "Hibiscus": "木槿属",
    "Camellia": "山茶属",
    "Rhododendron": "杜鹃属",
    "Magnolia": "木兰属",
    "Jasminum": "茉莉属",
    "Lonicera": "忍冬属",
    "Wisteria": "紫藤属",
    "Ipomoea": "番薯属",
    "Petunia": "碧冬茄属",
    "Tagetes": "万寿菊属",
    "Dianthus": "石竹属",
    "Viola": "堇菜属",
    "Lavandula": "薰衣草属",
    "Mentha": "薄荷属",
    "Ocimum": "罗勒属",
    "Hosta": "玉簪属",
    "Hemerocallis": "萱草属",
    "Platycodon": "桔梗属",
    "Gentiana": "龙胆属",
    "Bougainvillea": "叶子花属",
    "Clematis": "铁线莲属",
    "Forsythia": "连翘属",
    "Weigela": "锦带花属",
    "Lagerstroemia": "紫薇属",
    "Punica": "石榴属",
    "Portulaca": "马齿苋属",
    "Catharanthus": "长春花属",
    "Mirabilis": "紫茉莉属",
    "Polianthes": "晚香玉属",
    "Edgeworthia": "结香属",
    "Daphne": "瑞香属",
    "Michelia": "含笑属",
    "Trachelospermum": "络石属",
    "Verbena": "马鞭草属",
    "Delphinium": "翠雀属",
    "Aquilegia": "耧斗菜属",
    "Lamprocapnos": "荷包牡丹属",
    "Zantedeschia": "马蹄莲属",
    "Bellis": "雏菊属",
    "Myosotis": "勿忘草属",
    "Pelargonium": "天竺葵属",
    "Campsis": "凌霄属",
    "Malus": "苹果属",
    "Pyrus": "梨属",
    "Citrus": "柑橘属",
    "Gardenia": "栀子属",
    "Ixora": "龙船花属",
    "Impatiens": "凤仙花属",
    "Begonia": "秋海棠属",
    "Fuchsia": "倒挂金钟属",
    "Salvia": "鼠尾草属",
    "Geranium": "老鹳草属",
    "Primula": "报春花属",
    "Anemone": "银莲花属",
    "Peony": "芍药属",
    "Iris": "鸢尾属",
    "Allium": "葱属",
    "Hyacinthus": "风信子属",
    "Crocus": "番红花属",
    "Galanthus": "雪莲花属",
    "Nymphaea": "睡莲属",
    "Lotus": "莲属",
}

FAMILY_TAXONOMY: dict[str, tuple[str, str]] = {
    "睡莲科": ("双子叶植物纲", "睡莲目"),
    "莲科": ("双子叶植物纲", "山龙眼目"),
    "蔷薇科": ("双子叶植物纲", "蔷薇目"),
    "菊科": ("双子叶植物纲", "菊目"),
    "唇形科": ("双子叶植物纲", "唇形目"),
    "天门冬科": ("单子叶植物纲", "天门冬目"),
    "百合科": ("单子叶植物纲", "百合目"),
    "石蒜科": ("单子叶植物纲", "天门冬目"),
    "兰科": ("单子叶植物纲", "天门冬目"),
    "木犀科": ("双子叶植物纲", "唇形目"),
    "芍药科": ("双子叶植物纲", "虎耳草目"),
    "茄科": ("双子叶植物纲", "茄目"),
    "毛茛科": ("双子叶植物纲", "毛茛目"),
    "夹竹桃科": ("双子叶植物纲", "龙胆目"),
    "绣球科": ("双子叶植物纲", "虎耳草目"),
    "忍冬科": ("双子叶植物纲", "川续断目"),
    "凤仙花科": ("双子叶植物纲", "锦葵目"),
    "堇菜科": ("双子叶植物纲", "金虎尾目"),
    "酢浆草科": ("双子叶植物纲", "牻牛儿苗目"),
    "木兰科": ("双子叶植物纲", "木兰目"),
    "仙人掌科": ("双子叶植物纲", "石竹目"),
    "五加科": ("双子叶植物纲", "川续断目"),
    "报春花科": ("双子叶植物纲", "杜鹃花目"),
    "旋花科": ("双子叶植物纲", "茄目"),
    "棕榈科": ("单子叶植物纲", "棕榈目"),
    "禾本科": ("单子叶植物纲", "禾本目"),
    "泽泻科": ("单子叶植物纲", "泽泻目"),
    "鸢尾科": ("单子叶植物纲", "天门冬目"),
    "锦葵科": ("双子叶植物纲", "锦葵目"),
    "罂粟科": ("双子叶植物纲", "毛茛目"),
    "茜草科": ("双子叶植物纲", "龙胆目"),
    "樟科": ("双子叶植物纲", "樟目"),
    "豆科": ("双子叶植物纲", "豆目"),
    "天南星科": ("单子叶植物纲", "泽泻目"),
    "美人蕉科": ("单子叶植物纲", "姜目"),
    "桃金娘科": ("双子叶植物纲", "桃金娘目"),
    "杜鹃花科": ("双子叶植物纲", "杜鹃花目"),
    "龙胆科": ("双子叶植物纲", "龙胆目"),
    "紫茉莉科": ("双子叶植物纲", "石竹目"),
    "桔梗科": ("双子叶植物纲", "桔梗目"),
    "马鞭草科": ("双子叶植物纲", "唇形目"),
    "石竹科": ("双子叶植物纲", "石竹目"),
    "十字花科": ("双子叶植物纲", "十字花目"),
    "鸭跖草科": ("单子叶植物纲", "鸭跖草目"),
    "紫草科": ("双子叶植物纲", "紫草目"),
    "瑞香科": ("双子叶植物纲", "锦葵目"),
    "千屈菜科": ("双子叶植物纲", "桃金娘目"),
    "雨久花科": ("单子叶植物纲", "泽泻目"),
    "姜科": ("单子叶植物纲", "姜目"),
    "玄参科": ("双子叶植物纲", "唇形目"),
    "萝藦科": ("双子叶植物纲", "龙胆目"),
    "南天竹科": ("双子叶植物纲", "毛茛目"),
    "薯蓣科": ("单子叶植物纲", "薯蓣目"),
}

ALLOWED_IMAGE_LICENSES = frozenset(
    {
        "cc0",
        "cc0-1.0",
        "public domain",
        "pd",
        "cc-by",
        "cc-by-2.0",
        "cc-by-2.5",
        "cc-by-3.0",
        "cc-by-4.0",
        "cc-by-sa",
        "cc-by-sa-2.0",
        "cc-by-sa-3.0",
        "cc-by-sa-4.0",
    }
)

PINYIN_MAP: dict[str, str] = {
    "莲": "lian",
    "梅": "mei",
    "花": "hua",
    "月": "yue",
    "季": "ji",
    "牡": "mu",
    "丹": "dan",
    "水": "shui",
    "仙": "xian",
    "菊": "ju",
    "兰": "lan",
    "桂": "gui",
    "百": "bai",
    "合": "he",
    "郁": "yu",
    "金": "jin",
    "香": "xiang",
    "君": "jun",
    "子": "zi",
    "唐": "tang",
    "菖": "chang",
    "蒲": "pu",
    "仙": "xian",
    "人": "ren",
    "球": "qiu",
    "吊": "diao",
    "富": "fu",
    "贵": "gui",
    "竹": "zhu",
    "万": "wan",
    "年": "nian",
    "青": "qing",
    "黄": "huang",
    "杨": "yang",
    "迎": "ying",
    "春": "chun",
    "雀": "que",
    "曼": "man",
    "陀": "tuo",
    "罗": "luo",
    "地": "di",
    "榆": "yu",
    "旋": "xuan",
    "覆": "fu",
    "绿": "lv",
    "萝": "luo",
    "欢": "huan",
    "紫": "zi",
    "荆": "jing",
    "棣": "di",
    "棠": "tang",
    "孔": "kong",
    "雀": "que",
    "草": "cao",
    "蜀": "shu",
    "葵": "kui",
    "虞": "yu",
    "美": "mei",
    "人": "ren",
    "白": "bai",
    "头": "tou",
    "翁": "weng",
    "栀": "zhi",
    "槐": "huai",
    "树": "shu",
    "藤": "teng",
    "樱": "ying",
    "月": "yue",
    "风": "feng",
    "信": "xin",
    "蕉": "jiao",
    "睡": "shui",
    "龟": "gui",
    "背": "bei",
    "文": "wen",
    "心": "xin",
    "枝": "zhi",
    "一": "yi",
    "牛": "niu",
    "筋": "jin",
    "玉": "yu",
    "吉": "ji",
    "祥": "xiang",
    "苍": "cang",
    "术": "shu",
    "八": "ba",
    "角": "jiao",
    "盘": "pan",
    "杜": "du",
    "茎": "jing",
    "山": "shan",
    "淡": "dan",
    "天": "tian",
    "萍": "ping",
    "蓬": "peng",
    "油": "you",
    "菜": "cai",
    "铃": "ling",
    "梭": "suo",
    "鱼": "yu",
    "竹": "zhu",
    "狼": "lang",
    "尾": "wei",
    "洋": "yang",
    "葱": "cong",
    "缨": "ying",
    "叶": "ye",
    "马": "ma",
    "缨": "ying",
    "康": "kang",
    "乃": "nai",
    "馨": "xin",
    "马": "ma",
    "蹄": "ti",
    "矮": "ai",
    "牵": "qian",
    "牛": "niu",
    "寿": "shou",
    "天": "tian",
    "竺": "zhu",
    "雏": "chu",
    "石": "shi",
    "勿": "wu",
    "忘": "wang",
    "我": "wo",
    "三": "san",
    "色": "se",
    "堇": "jin",
    "凌": "ling",
    "霄": "xiao",
    "木": "mu",
    "槿": "jin",
    "蓉": "rong",
    "薇": "wei",
    "石": "shi",
    "榴": "liu",
    "铁": "tie",
    "线": "xian",
    "连": "lian",
    "连": "lian",
    "翘": "qiao",
    "锦": "jin",
    "带": "dai",
    "木": "mu",
    "香": "xiang",
    "蔷": "qiang",
    "海": "hai",
    "棠": "tang",
    "桃": "tao",
    "梨": "li",
    "杏": "xing",
    "结": "jie",
    "瑞": "rui",
    "含": "han",
    "笑": "xiao",
    "茉": "mo",
    "莉": "li",
    "银": "yin",
    "三": "san",
    "角": "jiao",
    "龙": "long",
    "胆": "dan",
    "桔": "jie",
    "梗": "geng",
    "飞": "fei",
    "燕": "yan",
    "晚": "wan",
    "夜": "ye",
    "来": "lai",
    "绣": "xiu",
    "络": "luo",
    "耧": "lou",
    "斗": "dou",
    "荷": "he",
    "包": "bao",
    "牡": "mu",
    "簪": "zan",
    "萱": "xuan",
    "太": "tai",
    "阳": "yang",
    "长": "chang",
    "春": "chun",
    "女": "nv",
    "薰": "xun",
    "迷": "mi",
    "迭": "die",
    "罗": "luo",
    "勒": "le",
    "薄": "bo",
    "荷": "he",
    "广": "guang",
    "茶": "cha",
    "杜": "du",
    "鹃": "juan",
    "芍": "shao",
    "药": "yao",
}


def slugify(title_zh: str, explicit: str | None = None) -> str:
    if explicit:
        return explicit
    chars = []
    for ch in title_zh:
        if ch in PINYIN_MAP:
            chars.append(PINYIN_MAP[ch])
        elif ch.isalnum():
            chars.append(ch.lower())
    slug = "-".join(part for part in "".join(chars).split("-") if part) or "plant"
    slug = re.sub(r"[^a-z0-9-]", "", slug)
    return slug[:80] or "plant"


def family_zh_from_latin(latin: str | None) -> str | None:
    if not latin:
        return None
    return FAMILY_ZH.get(latin.strip())


def genus_zh_from_latin(genus: str | None) -> str | None:
    if not genus:
        return None
    return GENUS_ZH_HINTS.get(genus.strip())


def infer_taxonomy(family_zh: str | None) -> tuple[str | None, str | None]:
    if not family_zh:
        return None, None
    return FAMILY_TAXONOMY.get(family_zh, ("双子叶植物纲", "蔷薇目"))


def is_species_relevant_text(text: str, scientific_name: str | None) -> bool:
    if not text or not scientific_name:
        return False
    return normalize_scientific_binomial(scientific_name) in text or any(
        part in text for part in normalize_scientific_binomial(scientific_name).split()
    )


def normalize_scientific_binomial(name: str | None) -> str:
    if not name:
        return ""
    parts = name.replace("×", " ").split()
    return " ".join(parts[:2]) if len(parts) >= 2 else name.strip()


def clean_wiki_text(text: str) -> str:
    text = re.sub(r"\[\d+\]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def strip_markdown(text: str) -> str:
    """去掉标题/引用/加粗等 Markdown，供养护推断与展示清洗。"""
    if not text:
        return ""
    text = re.sub(r"^#{1,6}\s*.+$", " ", text, flags=re.MULTILINE)
    text = re.sub(r"^>\s*.+$", " ", text, flags=re.MULTILINE)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    return clean_wiki_text(text)


CARE_AGGREGATOR_LABELS = ("光照：", "浇水：", "基质：", "繁殖：", "越冬越夏：", "施肥：")


def is_care_aggregator_blob(text: str) -> bool:
    return sum(1 for label in CARE_AGGREGATOR_LABELS if label in text) >= 2


def extract_care_label_value(text: str, label: str) -> str | None:
    match = re.search(rf"{re.escape(label)}[：:]\s*([^；\n]+)", text)
    if not match:
        return None
    value = match.group(1).strip().rstrip("。；;")
    return value if len(value) >= 4 else None


def normalize_care_field(value: str | None, *, prefer_label: str | None = None) -> str | None:
    if not value:
        return None
    cleaned = strip_markdown(value)
    if not cleaned:
        return None
    cleaned = re.sub(
        r"^(识别要点|分布与生态|栽培与应用|补充说明|文化与象征)\s+",
        "",
        cleaned,
    )
    if is_care_aggregator_blob(cleaned):
        if prefer_label:
            extracted = extract_care_label_value(cleaned, prefer_label)
            if extracted:
                return extracted[:260]
        return None
    half = len(cleaned) // 2
    if half > 40 and cleaned[:half] in cleaned[half:]:
        cleaned = cleaned[:half].strip()
    return cleaned[:260] if cleaned else None


def sanitize_care_dict(care: dict) -> dict:
    label_map = {
        "propagation_note": "繁殖",
        "ventilation_note": "越冬越夏",
        "distribution_note": None,
        "temperature_note": None,
        "fertilizer_note": "施肥",
        "pest_disease_note": None,
        "toxicity_note": None,
        "soil": None,
        "light": None,
        "watering": None,
        "hardiness_zone": None,
    }
    out = dict(care)
    for key, prefer in label_map.items():
        if key in out and isinstance(out[key], str):
            normalized = normalize_care_field(out[key], prefer_label=prefer)
            out[key] = normalized
    return out


def map_to_enum(value: str | None, allowed: frozenset[str], *, default: str = "不确定") -> str:
    if not value:
        return default
    if value in allowed:
        return value
    return default


def infer_habit(text: str) -> str:
    lower = text.lower()
    pairs = [
        ("水生", ("水生", "aquatic", "浮水", "挺水", "出水", "湿生")),
        ("藤本", ("藤本", "藤", "vine", "climbing")),
        ("灌木", ("灌木", "shrub")),
        ("乔木", ("乔木", "tree", "小乔木")),
        ("球根／鳞茎类", ("球根", "鳞茎", "bulb")),
        ("宿根草本", ("宿根", "perennial herb")),
        ("草本", ("草本", "herb")),
    ]
    for habit, keys in pairs:
        if any(k in text or k in lower for k in keys):
            if habit in PLANT_HABIT:
                return habit
    return "草本"


def infer_colors(text: str) -> list[str]:
    mapping = {
        "白": ("白", "white"),
        "黄": ("黄", "yellow"),
        "橙": ("橙", "orange"),
        "红": ("红", "red"),
        "粉": ("粉", "pink"),
        "紫": ("紫", "purple", "violet"),
        "蓝": ("蓝", "blue"),
        "绿": ("绿", "green"),
        "褐": ("褐", "brown"),
    }
    found: list[str] = []
    for color, keys in mapping.items():
        if color in FLOWER_COLORS and any(k in text for k in keys):
            found.append(color)
    return found[:4] or ["白"]


def infer_phenology(text: str) -> dict:
    season_map = {
        "春": ("春", "3月", "4月", "5月", "spring"),
        "夏": ("夏", "6月", "7月", "8月", "summer"),
        "秋": ("秋", "9月", "10月", "11月", "autumn", "fall"),
        "冬": ("冬", "12月", "1月", "2月", "winter"),
    }
    tags: list[str] = []
    for season, keys in season_map.items():
        if season in BLOOM_SEASON_TAGS and any(k in text for k in keys):
            tags.append(season)
    months = [int(m) for m in re.findall(r"(\d{1,2})月", text) if 1 <= int(m) <= 12]
    start = min(months) if months else None
    end = max(months) if months else None
    if not tags and start and end:
        from app.core.botanical_enums import MONTH_TO_SEASON

        tags = sorted({MONTH_TO_SEASON[m] for m in range(start, end + 1)}, key="春夏秋冬".index)
    if not tags:
        tags = ["夏"]
    return {
        "bloom_month_start": start,
        "bloom_month_end": end,
        "bloom_season_tags": tags[:3],
    }


def _care_sentences(text: str) -> list[str]:
    cleaned = strip_markdown(text)
    if not cleaned:
        return []
    parts = [s.strip() for s in re.split(r"(?<=[。！？!?])", cleaned) if len(s.strip()) >= 10]
    return [s for s in parts if not is_care_aggregator_blob(s)]


def _pick_care_snippet(
    text: str,
    keywords: tuple[str, ...],
    *,
    limit: int = 2,
    max_len: int = 240,
    exclude: tuple[str, ...] = (),
) -> str | None:
    hits = [
        s
        for s in _care_sentences(text)
        if any(k in s for k in keywords) and not any(e in s for e in exclude)
    ]
    if not hits:
        return None
    merged = " ".join(hits[:limit]).strip()
    return merged[:max_len] if merged else None


def _gbif_distribution_note(gbif_desc: str | None) -> str | None:
    if not gbif_desc:
        return None
    cleaned = clean_wiki_text(gbif_desc)
    if len(cleaned) < 16:
        return None
    if not re.search(r"[\u4e00-\u9fff]", cleaned) and len(cleaned) < 100:
        return None
    return cleaned[:260]


DEFAULT_PROPAGATION: dict[str, str] = {
    "水生": "分株繁殖为主，春季将带根匍匐茎或走茎分丛，栽植于浅水或湿润基质",
    "藤本": "扦插或压条繁殖，夏季半木质化嫩枝扦插易生根",
    "灌木": "扦插或压条繁殖，硬枝扦插宜早春、嫩枝扦插宜夏季",
    "乔木": "播种育苗或扦插繁殖，大规模生产可嫁接优良品种",
    "球根／鳞茎类": "子球分栽或鳞片扦插，花后自然分球另植",
    "宿根草本": "分株繁殖为主，春季萌芽前或秋季分株易成活",
    "草本": "分株或扦插繁殖，春秋生长季进行成活率高",
}


def _default_propagation(habit: str) -> str:
    return DEFAULT_PROPAGATION.get(habit, "分株或扦插繁殖，宜在生长旺盛期进行")


def _default_ventilation(habit: str, light: str, combined: str) -> str:
    parts: list[str] = []
    if any(k in combined for k in ("热带", "不耐寒", "温室", "室内")):
        parts.append("冬季移入温暖处防冻，保持5℃以上并适当通风")
    elif any(k in combined for k in ("耐寒", "落叶", "休眠", "地上部枯萎")):
        parts.append("冬季休眠期减少浇水，清除枯叶并保持环境通风")
    else:
        parts.append("日常保持良好通风，避免长期闷热高湿导致烂根")

    if habit == "水生":
        parts.append("夏季高温注意换水增氧，冬季防长期冰冻")
    elif light == "全日照" or any(k in combined for k in ("越夏", "夏季高温", "盛夏")):
        parts.append("盛夏适当遮阴或加强通风，避免盆土长期积水")
    return "；".join(parts)[:260]


def _default_distribution(habit: str, gbif_desc: str | None, combined: str) -> str | None:
    snippet = _pick_care_snippet(
        combined,
        ("分布", "原产", "产于", "生长于", "栽培于", "引种", "遍布", "我国", "亚洲", "欧洲", "温带", "热带"),
        limit=2,
        max_len=260,
    )
    if snippet:
        return snippet
    if gbif_desc:
        note = _gbif_distribution_note(gbif_desc)
        if note:
            return note
    if habit == "水生":
        return "常见于淡水湖泊、池塘及流速较缓的河川，亦广泛人工池栽"
    return "在适宜气候区广泛栽培，具体分布因类群与引种历史而异"


def infer_care(
    text: str,
    *,
    gbif_desc: str | None = None,
    habit: str | None = None,
    cultivation_text: str | None = None,
) -> dict:
    cultivation = cultivation_text or ""
    combined = f"{text}\n{cultivation}\n{gbif_desc or ''}"
    habit = habit or infer_habit(combined)
    light = "半日照"
    if any(k in combined for k in ("全日照", "喜阳", "向阳", "full sun")):
        light = "全日照"
    elif any(k in combined for k in ("耐阴", "散射光", "半阴", "shade")):
        light = "散射光" if "散射" in combined else "耐阴"
    watering = "见干见湿"
    if any(k in combined for k in ("保持湿润", "喜湿", "moist")):
        watering = "保持湿润"
    elif any(k in combined for k in ("少水", "耐旱", "dry")):
        watering = "少水"
    soil_match = re.search(r"(土壤[^。；]{4,120}|medium[^.]{4,120})", combined)
    soil = soil_match.group(1)[:200] if soil_match else "疏松肥沃、排水良好的壤土"

    tox = _pick_care_snippet(combined, ("有毒", "毒性", "误食", "poison", "toxic"), limit=1)
    if tox:
        tox = f"{tox}（仅供参考，勿作医疗依据）"[:240]

    temp_note = _pick_care_snippet(
        combined,
        ("℃", "温度", "冬季", "夏季高温", "霜冻", "低温", "高温"),
        limit=2,
    )
    hardiness = None
    if any(k in combined for k in ("耐寒", "hardy", "USDA", "霜冻")):
        zone_match = re.search(r"(USDA[^。；]{0,32}|耐寒[^。；]{4,80})", combined)
        hardiness = zone_match.group(1)[:80] if zone_match else "有一定耐寒性，具体适生区请结合本地气候判断"

    ventilation = _pick_care_snippet(
        combined,
        ("通风", "越夏", "越冬", "Winter", "夏季遮阴", "防涝", "排水", "空气湿度"),
        limit=2,
        exclude=("盛开", "花期", "开花", "观花", "赏莲", "象征"),
    )
    if not ventilation and cultivation:
        ventilation = _pick_care_snippet(
            cultivation,
            ("通风", "越夏", "越冬", "冬季", "夏季", "防寒", "遮阴", "防涝"),
            limit=2,
            exclude=("盛开", "花期", "开花"),
        )

    distribution = _pick_care_snippet(
        combined,
        ("分布", "原产", "产于", "生长于", "栽培于", "引种", "遍布", "我国", "native to", "distributed"),
        limit=2,
        max_len=260,
    )
    if not distribution and gbif_desc:
        distribution = _gbif_distribution_note(gbif_desc)
    if not distribution:
        distribution = _default_distribution(habit, gbif_desc, combined)

    propagation = _pick_care_snippet(
        combined,
        ("扦插", "播种", "分株", "分球", "分蘖", "压条", "组织培养", "繁殖"),
        limit=2,
    )
    if not propagation and cultivation:
        propagation = _pick_care_snippet(
            cultivation,
            ("扦插", "播种", "分株", "分球", "分蘖", "压条", "繁殖", "插条"),
            limit=2,
        )
    if propagation:
        propagation = propagation[:220]
    else:
        extracted = extract_care_label_value(strip_markdown(combined), "繁殖")
        if extracted:
            propagation = extracted[:220]
    if not propagation:
        for label, keys in (
            ("扦插繁殖为主", ("扦插",)),
            ("播种繁殖", ("播种", "撒种")),
            ("分株或分球繁殖", ("分株", "分球", "分蘖")),
            ("压条繁殖", ("压条",)),
        ):
            if any(k in combined for k in keys):
                propagation = label
                break
    if not propagation:
        propagation = _default_propagation(habit)

    pest = _pick_care_snippet(
        combined,
        ("病虫害", "蚜虫", "红蜘蛛", "白粉病", "腐烂", "霉病", "pest", "disease"),
        limit=2,
    )
    if not pest and cultivation:
        pest = _pick_care_snippet(
            cultivation,
            ("病虫害", "蚜虫", "红蜘蛛", "白粉病", "腐烂", "霉病"),
            limit=1,
        )

    fertilizer = _pick_care_snippet(combined, ("施肥", "肥料", "薄肥", "追肥"), limit=1)
    if not fertilizer and cultivation:
        fertilizer = _pick_care_snippet(cultivation, ("施肥", "肥料", "薄肥", "追肥"), limit=1)
    if not fertilizer and "肥" in combined:
        fertilizer = "生长季薄肥勤施"

    if not ventilation:
        extracted = extract_care_label_value(strip_markdown(combined), "越冬越夏")
        if extracted:
            ventilation = extracted[:260]
    if not ventilation:
        ventilation = _default_ventilation(habit, light, combined)

    result = {
        "light": light,
        "watering": watering,
        "soil": soil,
        "hardiness_zone": hardiness,
        "temperature_note": temp_note,
        "fertilizer_note": fertilizer,
        "toxicity_note": tox,
        "propagation_note": propagation,
        "distribution_note": distribution,
        "ventilation_note": ventilation,
        "pest_disease_note": pest,
    }
    return sanitize_care_dict(result)


def build_morphology(text: str, *, habit: str | None = None) -> dict:
    habit = habit or infer_habit(text)
    inflor = "单生"
    if "头状" in text:
        inflor = "头状花序"
    elif "伞形" in text:
        inflor = "伞形花序"
    elif "总状" in text:
        inflor = "总状花序"
    elif "圆锥" in text:
        inflor = "圆锥花序"
    symmetry = "两侧对称" if any(k in text for k in ("两侧对称", "蝶形", "唇瓣")) else "辐射对称"
    return {
        "plant_habit": map_to_enum(habit, PLANT_HABIT, default="草本"),
        "leaf_phylotaxy": map_to_enum("互生", LEAF_PHYLOTAXY),
        "leaf_shape_simple": map_to_enum("卵形", LEAF_SHAPE_SIMPLE),
        "inflorescence_type": map_to_enum(inflor, INFLORESCENCE_TYPE),
        "flower_symmetry": map_to_enum(symmetry, FLOWER_SYMMETRY),
        "flower_colors": [c for c in infer_colors(text) if c in FLOWER_COLORS],
    }


def infer_tag_slugs(care: dict, morphology: dict) -> list[str]:
    tags: list[str] = []
    light = str(care.get("light") or "")
    habit = str(morphology.get("plant_habit") or "")
    if "耐阴" in light or "散射" in light:
        tags.append("shade-loving")
    elif "全日照" in light:
        tags.append("sun-loving")
    if habit == "水生":
        tags.append("aquatic")
    if not tags:
        tags.append("sun-loving")
    return tags


def normalize_license(raw: str | None) -> str | None:
    if not raw:
        return None
    key = raw.lower().replace(" ", "-")
    if "cc0" in key or "public" in key:
        return "CC0-1.0"
    if "by-sa" in key:
        return "CC BY-SA 4.0"
    if "by" in key:
        return "CC BY 4.0"
    return raw


def license_allowed(raw: str | None) -> bool:
    if not raw:
        return False
    key = raw.lower()
    if "nc" in key or "nd" in key:
        return False
    return any(token in key for token in ALLOWED_IMAGE_LICENSES)


def completeness_score(article: dict) -> float:
    score = 0.0
    if article.get("body_zh") and len(article["body_zh"]) > 800:
        score += 0.25
    elif article.get("body_zh") and len(article["body_zh"]) > 200:
        score += 0.15
    if article.get("scientific_name"):
        score += 0.15
    if article.get("family_zh"):
        score += 0.1
    phenology = article.get("phenology") or {}
    if phenology.get("bloom_season_tags"):
        score += 0.15
    care = article.get("care") or {}
    if care.get("light"):
        score += 0.15
    if article.get("sources"):
        score += 0.1
    if article.get("_image"):
        score += 0.1
    return round(min(score, 1.0), 2)
