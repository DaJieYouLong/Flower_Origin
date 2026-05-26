def test_contribution_snapshot_requires_content():
    import pytest
    from pydantic import ValidationError

    from app.schemas.contribution import ContributionSnapshot

    with pytest.raises(ValidationError):
        ContributionSnapshot()


def test_contribution_snapshot_accepts_body():
    from app.schemas.contribution import ContributionSnapshot

    snap = ContributionSnapshot(body_zh="修订正文")
    assert snap.body_zh == "修订正文"


def test_article_editable_snapshot_from_article():
    from datetime import UTC, datetime
    from uuid import uuid4

    from app.services.contribution import article_to_editable_snapshot

    class FakeAlias:
        alias = "荷花"
        sort_order = 0

    class FakeArticle:
        title_zh = "莲"
        summary_zh = "摘要"
        family_zh = "睡莲科"
        genus_zh = "莲属"
        scientific_name = "Nelumbo nucifera"
        body_zh = "正文"
        care = {"light": "全日照"}
        phenology = {"bloom_season_tags": ["夏"]}
        morphology = {"plant_habit": "水生"}
        sources = []
        aliases = [FakeAlias()]

    snap = article_to_editable_snapshot(FakeArticle())
    assert snap.title_zh == "莲"
    assert snap.aliases == ["荷花"]
    assert snap.care.light == "全日照"
