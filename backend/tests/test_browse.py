import pytest


@pytest.mark.asyncio
async def test_list_browse_articles_invalid_page(client_with_db):
    response = await client_with_db.get("/api/v1/browse/articles", params={"page": 0})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_calendar_articles_invalid_month(client_with_db):
    response = await client_with_db.get("/api/v1/calendar/articles", params={"month": 13})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_browse_taxonomy_facets_empty(client_with_db):
    class FakeResult:
        def all(self):
            return []

    class FakeSession:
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
        response = await ac.get("/api/v1/browse/taxonomy/facets")
    app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["taxon_class"] == []
