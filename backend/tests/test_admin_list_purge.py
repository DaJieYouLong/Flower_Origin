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
async def test_admin_purge_returns_501_when_not_configured(client, monkeypatch):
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


@pytest.mark.asyncio
async def test_admin_purge_calls_webhook_when_configured(client, monkeypatch):
    from types import SimpleNamespace
    from uuid import uuid4

    from app.core.config import Settings, get_settings
    from app.core.deps import require_admin
    from app.main import app

    calls: list[dict] = []

    class FakeResponse:
        def raise_for_status(self) -> None:
            return None

    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return None

        async def post(self, url, json, headers):
            calls.append({"url": url, "json": json, "headers": headers})
            return FakeResponse()

    monkeypatch.setattr("app.services.cache_purge.httpx.AsyncClient", lambda **_kw: FakeClient())

    def fake_settings():
        return Settings(
            PURGE_WEBHOOK_SECRET="test-secret",
            PURGE_FORCE_IN_DEV=True,
            SITE_BASE_URL="http://127.0.0.1:3000",
        )

    app.dependency_overrides[get_settings] = fake_settings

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
        app.dependency_overrides.pop(get_settings, None)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["message"] == "purge_requested"
    assert len(calls) == 1
    assert calls[0]["json"] == {"slug": "demo-lian"}
    assert calls[0]["headers"]["X-Purge-Secret"] == "test-secret"


def test_is_purge_configured_requires_secret_and_non_dev_or_force():
    from app.core.config import Settings
    from app.services.cache_purge import is_purge_configured, resolve_purge_webhook_url

    base = Settings()
    assert is_purge_configured(base) is False

    forced = Settings(PURGE_WEBHOOK_SECRET="secret", PURGE_FORCE_IN_DEV=True)
    assert is_purge_configured(forced) is True
    assert resolve_purge_webhook_url(forced).endswith("/api/internal/purge-article")

    cloudflare_only = Settings(CLOUDFLARE_ZONE_ID="zone", CLOUDFLARE_API_TOKEN="token")
    assert is_purge_configured(cloudflare_only) is True


@pytest.mark.asyncio
async def test_purge_uses_cloudflare_when_configured(client, monkeypatch):
    from types import SimpleNamespace
    from uuid import uuid4

    from app.core.config import Settings, get_settings
    from app.core.deps import require_admin
    from app.main import app

    calls: list[str] = []

    class FakeResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self):
            return {"success": True}

    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return None

        async def post(self, url, **kwargs):
            calls.append(url)
            return FakeResponse()

    monkeypatch.setattr("app.services.cache_purge.httpx.AsyncClient", lambda **_kw: FakeClient())

    def fake_settings():
        return Settings(
            CLOUDFLARE_ZONE_ID="zone123",
            CLOUDFLARE_API_TOKEN="cf-token",
            SITE_BASE_URL="https://example.com",
        )

    app.dependency_overrides[get_settings] = fake_settings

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
        app.dependency_overrides.pop(get_settings, None)

    assert response.status_code == 200
    assert any("cloudflare.com" in url for url in calls)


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
