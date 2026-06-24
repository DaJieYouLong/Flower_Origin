from app.schemas.botanical_summary import MorphologySummary, PhenologySummary


def test_morphology_from_storage_drops_invalid_display_roles():
    summary = MorphologySummary.from_storage(
        {
            "plant_habit": "水生",
            "display_roles": ["观花", "水生"],
            "flower_colors": ["粉", "invalid-color"],
        },
    )
    assert summary.plant_habit == "水生"
    assert summary.display_roles == ["观花"]
    assert summary.flower_colors == ["粉"]


def test_phenology_from_storage_drops_invalid_season_tags():
    summary = PhenologySummary.from_storage(
        {
            "bloom_month_start": 6,
            "bloom_month_end": 9,
            "bloom_season_tags": ["夏", "bad-season"],
        },
    )
    assert summary.bloom_month_start == 6
    assert summary.bloom_season_tags == ["夏"]
