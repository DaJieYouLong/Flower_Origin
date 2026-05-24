import pytest


@pytest.mark.asyncio
async def test_get_article_not_found(client_with_db):
    response = await client_with_db.get("/api/v1/articles/nonexistent-slug")
    assert response.status_code == 404
    assert response.json()["detail"] == "article_not_found"
