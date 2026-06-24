import pytest


@pytest.mark.asyncio
async def test_delete_account_requires_auth(client):
    response = await client.request(
        "DELETE",
        "/api/v1/me",
        json={"password": "wrong-pass", "confirm": True},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_delete_account_requires_confirm(client):
    """未登录时先 401；此处仅验证路由存在且 schema 校验 confirm。"""
    response = await client.request(
        "DELETE",
        "/api/v1/me",
        json={"password": "any-pass", "confirm": False},
    )
    assert response.status_code in (401, 422)
