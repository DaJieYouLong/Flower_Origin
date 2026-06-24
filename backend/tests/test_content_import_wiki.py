from scripts.content_import.constants import infer_care
from scripts.content_import.wiki_body import build_encyclopedia_body


def test_build_encyclopedia_body_multi_section():
    intro = (
        "薄荷是唇形科薄荷属多年生草本，高30至60厘米，叶片对生有锯齿。"
        "原产于欧洲与亚洲温带地区，现广泛栽培。"
        "常用于泡茶与调味，亦作园林地被。"
        "民间认为薄荷象征清新与活力。"
    )
    body = build_encyclopedia_body(intro, intro, None)
    assert "## 识别要点" in body
    assert body.count("##") >= 2
    assert len(body) > 100


def test_infer_care_fills_distribution_and_propagation():
    text = (
        "原产于地中海沿岸，我国各地广泛栽培。"
        "喜全日照，保持湿润，冬季需防寒，夏季注意通风。"
        "常用扦插繁殖。偶有蚜虫危害。"
    )
    care = infer_care(text)
    assert care.get("distribution_note")
    assert care.get("propagation_note")
    assert care.get("ventilation_note") or care.get("temperature_note")
    assert care.get("light") == "全日照"


def test_infer_care_habit_defaults():
    care = infer_care("常见观赏花卉。", habit="草本")
    assert care.get("propagation_note")
    assert care.get("ventilation_note")
    assert care.get("distribution_note")


def test_infer_care_rejects_markdown_body_pollution():
    polluted = (
        "## 分布与生态\n\n"
        "在适宜气候区广泛栽培，具体分布因类群与引种历史而异 花期多集中在夏季。\n\n"
        "## 栽培与应用\n\n"
        "光照：全日照；浇水：见干见湿；基质：土壤；繁殖：扦插繁殖；越冬越夏：日常通风。"
    )
    care = infer_care(polluted, habit="藤本")
    assert care.get("distribution_note")
    assert "##" not in (care.get("distribution_note") or "")
    assert care.get("propagation_note") == "扦插繁殖"
    assert care.get("ventilation_note") == "日常通风"


def test_build_metadata_encyclopedia_body():
    from scripts.content_import.wiki_body import build_metadata_encyclopedia_body

    body = build_metadata_encyclopedia_body(
        title_zh="富贵竹",
        scientific_name="Dracaena sanderiana",
        family_zh="天门冬科",
        genus_zh="龙血树属",
        class_zh="单子叶植物纲",
        order_zh="天门冬目",
        aliases=["开运竹", "万年竹"],
        morphology={"plant_habit": "草本", "flower_colors": ["白"], "inflorescence_type": "圆锥花序", "flower_symmetry": "辐射对称"},
        phenology={"bloom_season_tags": ["夏"], "bloom_month_start": 6, "bloom_month_end": 8},
        care={"light": "散射光", "watering": "保持湿润", "soil": "疏松基质", "propagation_note": "分株繁殖", "distribution_note": "原产中非，现广泛室内栽培", "ventilation_note": "夏季通风"},
        wiki_extract="富贵竹属天门冬科龙血树属，常作室内观赏。",
    )
    assert "## 识别要点" in body
    assert "富贵竹" in body
    assert len(body) > 200
    assert "常见观赏植物，详见条目来源" not in body
