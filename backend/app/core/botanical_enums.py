"""SRS §7.5 封闭枚举（与 docs/product 三入口重构一致）。"""

BLOOM_SEASON_TAGS = frozenset({"春", "夏", "秋", "冬", "全年", "多季"})

PLANT_HABIT = frozenset(
    {
        "草本",
        "亚灌木",
        "灌木",
        "乔木",
        "藤本",
        "宿根草本",
        "球根／鳞茎类",
        "水生",
        "其他",
        "不确定",
    }
)

LEAF_PHYLOTAXY = frozenset(
    {
        "互生",
        "对生",
        "轮生",
        "簇生",
        "基生",
        "莲座状",
        "不适用（无明显营养叶）",
        "不确定",
    }
)

LEAF_SHAPE_SIMPLE = frozenset(
    {
        "针形",
        "线形",
        "卵形",
        "心形",
        "肾形",
        "椭圆形",
        "披针形",
        "掌状裂",
        "羽状复叶",
        "鳞叶",
        "其他",
        "不确定",
    }
)

INFLORESCENCE_TYPE = frozenset(
    {
        "单生",
        "总状花序",
        "穗状花序",
        "伞形花序",
        "头状花序",
        "圆锥花序",
        "聚伞花序",
        "伞房花序",
        "隐头花序",
        "柔荑花序",
        "其他",
        "不确定",
    }
)

FLOWER_SYMMETRY = frozenset({"辐射对称", "两侧对称", "不对称", "不确定"})

FLOWER_COLORS = frozenset(
    {"白", "黄", "橙", "红", "粉", "紫", "蓝", "绿", "褐", "黑", "复色／条纹"}
)

LEAF_TEXTURE = frozenset({"皮革质", "纸质", "蜡质", "肉质", "膜质", "毛茸", "其他", "不确定"})

LEAF_PERSISTENCE = frozenset({"常绿", "落叶", "半常绿", "不确定"})

DISPLAY_ROLES = frozenset(
    {"观花", "观叶", "观果", "观茎", "多肉", "攀援", "地被", "芳香", "不确定"}
)

CALENDAR_SEASONS = frozenset({"春", "夏", "秋", "冬"})

# month (1-12) -> season for articles with only bloom_season_tags
MONTH_TO_SEASON: dict[int, str] = {
    1: "冬",
    2: "冬",
    3: "春",
    4: "春",
    5: "春",
    6: "夏",
    7: "夏",
    8: "夏",
    9: "秋",
    10: "秋",
    11: "秋",
    12: "冬",
}
