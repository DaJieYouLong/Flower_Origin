import pytest


@pytest.mark.asyncio
async def test_list_atlas_articles_invalid_page(client_with_db):
    response = await client_with_db.get("/api/v1/atlas/articles", params={"page": 0})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_atlas_articles_empty(client_with_db):
    class FakeScalars:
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
        response = await ac.get("/api/v1/atlas/articles", params={"page": 1, "page_size": 20})
    app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["total"] == 0
