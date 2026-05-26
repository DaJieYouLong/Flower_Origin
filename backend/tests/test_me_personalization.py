import pytest


@pytest.mark.asyncio
async def test_list_favorites_requires_auth(client):
    response = await client.get("/api/v1/me/favorites")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_list_notes_requires_auth(client):
    response = await client.get("/api/v1/me/notes")
    assert response.status_code == 401


def test_sanitize_note_content():
    from app.services.note import sanitize_note_content

    assert sanitize_note_content("  hello\x00world  ") == "helloworld"
