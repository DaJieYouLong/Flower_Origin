import pytest


@pytest.mark.asyncio
async def test_admin_list_articles_requires_admin(client):
    response = await client.get("/api/v1/admin/articles")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_admin_purge_requires_admin(client):
    response = await client.post(
        "/api/v1/admin/cache/purge-article",
        json={"slug": "demo-lian"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_admin_purge_returns_501(client, monkeypatch):
    from types import SimpleNamespace
    from uuid import uuid4

    from app.core.deps import require_admin
    from app.main import app

    async def fake_require_admin():
        return SimpleNamespace(id=uuid4())

    app.dependency_overrides[require_admin] = fake_require_admin
    try:
        response = await client.post(
            "/api/v1/admin/cache/purge-article",
            json={"slug": "demo-lian"},
        )
    finally:
        app.dependency_overrides.pop(require_admin, None)

    assert response.status_code == 501
    body = response.json()
    assert body["status"] == "not_implemented"
    assert body["slug"] == "demo-lian"


def test_list_articles_service_count():
    import asyncio
    from uuid import uuid4

    from app.models.article import ArticleStatus
    from app.services import admin_article as svc

    class FakeArticle:
        def __init__(self, slug: str) -> None:
            self.id = uuid4()
            self.slug = slug
            self.title_zh = slug
            self.status = ArticleStatus.published
            self.updated_at = "2026-01-01T00:00:00Z"

    articles = [FakeArticle("a"), FakeArticle("b")]

    class FakeResult:
        def __init__(self, rows):
            self._rows = rows

        def scalars(self):
            return self

        def all(self):
            return self._rows

    class FakeSession:
        async def scalar(self, stmt):
            return 2

        async def execute(self, stmt):
            return FakeResult(articles)

    async def run():
        items, total = await svc.list_articles(FakeSession(), page=1, page_size=20)
        assert total == 2
        assert len(items) == 2

    asyncio.run(run())
