from app.services.catalog_filters import build_morphology_filters


def test_build_morphology_filters_empty():
    assert build_morphology_filters(
        plant_habit=None,
        leaf_phylotaxy=None,
        leaf_shape_simple=None,
        leaf_texture=None,
        leaf_persistence=None,
        inflorescence_type=None,
        flower_symmetry=None,
        flower_colors=None,
        display_roles=None,
    ) == []
