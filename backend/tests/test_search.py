import pytest


@pytest.mark.asyncio
async def test_search_empty_query_returns_suggestions(client_with_db):
    class FakeSession:
        async def scalar(self, _stmt):
            return 0

        async def execute(self, _stmt):
            class FakeResult:
                def scalars(self):
                    class FakeScalars:
                        def unique(self):
                            return self

                        def all(self):
                            return []

                    return FakeScalars()

            return FakeResult()

    async def override_get_db():
        yield FakeSession()

    from app.db.session import get_db
    from app.main import app
    from httpx import ASGITransport, AsyncClient

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/api/v1/search", params={"page": 1, "page_size": 20})
    app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["total"] == 0
    assert len(body["suggestions"]) >= 1


@pytest.mark.asyncio
async def test_search_invalid_page(client_with_db):
    response = await client_with_db.get("/api/v1/search", params={"page": 0, "q": "莲"})
    assert response.status_code == 422


def test_build_search_document_joins_aliases():
    from app.services.search_document import build_search_document

    doc = build_search_document(
        title_zh="莲",
        summary_zh="水生花卉",
        scientific_name="Nelumbo nucifera",
        family_zh="睡莲科",
        genus_zh="莲属",
        body_zh="正文",
        aliases=["荷花", "芙蓉"],
    )
    assert "莲" in doc
    assert "荷花" in doc
    assert "Nelumbo nucifera" in doc


@pytest.mark.asyncio
async def test_search_structured_filter_only(client_with_db):
    class FakeScalars:
        def unique(self):
            return self

        def all(self):
            return []

    class FakeResult:
        def scalars(self):
            return FakeScalars()

    class FakeSession:
        async def scalar(self, _stmt):
            return 0

        async def execute(self, _stmt):
            return FakeResult()

    async def override_get_db():
        yield FakeSession()

    from app.db.session import get_db
    from app.main import app
    from httpx import ASGITransport, AsyncClient

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get(
            "/api/v1/search",
            params={"page": 1, "page_size": 20, "plant_habit": "herbaceous"},
        )
    app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["suggestions"] == []


def test_has_structured_filters_includes_atlas_fields():
    from app.services.search import _has_structured_filters

    assert _has_structured_filters(
        tag=None,
        family=None,
        genus=None,
        bloom_season=["spring"],
        plant_habit=None,
        bloom_month_start=None,
        bloom_month_end=None,
        leaf_phylotaxy=None,
        leaf_shape_simple=None,
        leaf_texture=None,
        leaf_persistence=None,
        inflorescence_type=None,
        flower_symmetry=None,
        flower_colors=None,
        display_roles=None,
    )


def test_build_match_snippet_finds_title():
    from app.services.search import _build_match_snippet

    class FakeArticle:
        summary_zh = None
        title_zh = "玫瑰"
        scientific_name = None
        search_document = "玫瑰 蔷薇科"

    snippet = _build_match_snippet(FakeArticle(), "玫瑰")
    assert snippet == "玫瑰"
