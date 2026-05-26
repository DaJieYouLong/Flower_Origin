import pytest


@pytest.mark.asyncio
async def test_get_article_not_found(client_with_db):
    response = await client_with_db.get("/api/v1/articles/nonexistent-slug")
    assert response.status_code == 404
    assert response.json()["detail"] == "article_not_found"


@pytest.mark.asyncio
async def test_list_articles_invalid_page(client_with_db):
    response = await client_with_db.get("/api/v1/articles", params={"page": 0})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_articles_empty(client_with_db):
    class FakeScalars:
        def unique(self):
            return self

        def all(self):
            return []

    class FakeResult:
        def scalar_one_or_none(self):
            return None

        def scalars(self):
            return FakeScalars()

    class FakeSession:
        def __init__(self) -> None:
            self._calls = 0

        async def scalar(self, _stmt):
            return 0

        async def execute(self, _stmt):
            return FakeResult()

    async def override_get_db():
        yield FakeSession()

    from app.db.session import get_db
    from app.main import app

    app.dependency_overrides[get_db] = override_get_db
    from httpx import ASGITransport, AsyncClient

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/api/v1/articles", params={"page": 1, "page_size": 20})
    app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["total"] == 0
    assert body["page"] == 1
    assert body["page_size"] == 20


def test_article_detail_includes_care():
    from datetime import UTC, datetime
    from uuid import uuid4

    from app.schemas.article import ArticleDetail

    class FakeArticle:
        id = uuid4()
        slug = "demo-lian"
        title_zh = "莲"
        summary_zh = None
        family_zh = None
        genus_zh = None
        scientific_name = None
        body_zh = "正文"
        care = {
            "light": "全日照",
            "watering": "保持湿润",
            "soil": "塘泥",
        }
        sources = []
        aliases = []
        tags = []
        created_at = datetime.now(UTC)
        updated_at = datetime.now(UTC)

    detail = ArticleDetail.from_article(FakeArticle())
    assert detail.care.light == "全日照"
    assert detail.care.watering == "保持湿润"
    assert detail.care.soil == "塘泥"


def test_article_detail_includes_sources():
    from datetime import UTC, datetime
    from uuid import uuid4

    from app.schemas.article import ArticleDetail

    class FakeArticle:
        id = uuid4()
        slug = "demo-lian"
        title_zh = "莲"
        summary_zh = "摘要"
        family_zh = "睡莲科"
        genus_zh = "莲属"
        scientific_name = "Nelumbo nucifera"
        body_zh = "正文"
        care = {}
        sources = [
            {
                "source_url": "https://example.com/species",
                "license": "CC BY 4.0",
                "display_name": "Example DB",
                "verified_by_admin": True,
            }
        ]
        aliases = []
        tags = []
        created_at = datetime.now(UTC)
        updated_at = datetime.now(UTC)

    detail = ArticleDetail.from_article(FakeArticle())
    assert len(detail.sources) == 1
    assert detail.sources[0].source_url == "https://example.com/species"
    assert detail.family_zh == "睡莲科"


def test_article_detail_includes_aliases_and_tags():
    from datetime import UTC, datetime
    from uuid import uuid4

    from app.schemas.article import ArticleDetail

    class FakeAlias:
        def __init__(self, alias: str, sort_order: int) -> None:
            self.alias = alias
            self.sort_order = sort_order

    class FakeTag:
        slug = "aquatic"
        name_zh = "水生"

    class FakeArticle:
        id = uuid4()
        slug = "demo-lian"
        title_zh = "莲"
        summary_zh = None
        family_zh = None
        genus_zh = None
        scientific_name = "Nelumbo nucifera"
        body_zh = "正文"
        care = {}
        sources = []
        aliases = [FakeAlias("荷花", 0), FakeAlias("芙蓉", 10)]
        tags = [FakeTag()]
        created_at = datetime.now(UTC)
        updated_at = datetime.now(UTC)

    detail = ArticleDetail.from_article(FakeArticle())
    assert detail.aliases == ["荷花", "芙蓉"]
    assert detail.tags[0].slug == "aquatic"
    assert detail.scientific_name == "Nelumbo nucifera"


@pytest.mark.asyncio
async def test_get_article_slug_redirect(client, monkeypatch):
    from types import SimpleNamespace

    from app.services import article as article_service

    async def fake_get_published(_session, slug: str):
        if slug == "demo-lian":
            return SimpleNamespace(
                id="00000000-0000-0000-0000-000000000001",
                slug="demo-lian",
                title_zh="莲",
                summary_zh=None,
                family_zh=None,
                genus_zh=None,
                scientific_name="Nelumbo nucifera",
                body_zh="正文",
                care={},
                sources=[],
                aliases=[],
                tags=[],
                created_at="2026-01-01T00:00:00Z",
                updated_at="2026-01-01T00:00:00Z",
            )
        return None

    async def fake_redirect(_session, slug: str):
        if slug == "demo-lian-legacy":
            return SimpleNamespace(new_slug="demo-lian")
        return None

    monkeypatch.setattr(article_service, "get_published_article_by_slug", fake_get_published)
    monkeypatch.setattr(article_service, "get_slug_redirect", fake_redirect)

    response = await client.get(
        "/api/v1/articles/demo-lian-legacy",
        follow_redirects=False,
    )
    assert response.status_code == 301
    assert response.headers["location"].endswith("/api/v1/articles/demo-lian")
