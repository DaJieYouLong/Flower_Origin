import pytest


def test_article_detail_includes_atlas_images():
    from datetime import UTC, datetime
    from uuid import uuid4

    from app.schemas.article import ArticleDetail

    class FakeImage:
        def __init__(self, *, is_cover: bool, sort_order: int, public_url: str) -> None:
            self.id = uuid4()
            self.object_key = f"articles/{uuid4()}/cover.png"
            self.public_url = public_url
            self.caption = "封面"
            self.sort_order = sort_order
            self.is_cover = is_cover
            self.mime = "image/png"
            self.width = 1
            self.height = 1
            self.source_url = None
            self.license = "CC0-1.0"

    class FakeArticle:
        id = uuid4()
        slug = "demo-lian"
        title_zh = "莲"
        summary_zh = None
        family_zh = None
        genus_zh = None
        scientific_name = None
        body_zh = "正文"
        care = {}
        sources = []
        aliases = []
        tags = []
        images = [
            FakeImage(is_cover=False, sort_order=10, public_url="http://example.com/a.png"),
            FakeImage(is_cover=True, sort_order=0, public_url="http://example.com/cover.png"),
        ]
        created_at = datetime.now(UTC)
        updated_at = datetime.now(UTC)

    detail = ArticleDetail.from_article(FakeArticle())
    assert len(detail.atlas_images) == 2
    assert detail.cover_url == "http://example.com/cover.png"
    assert detail.atlas_images[0].sort_order == 0
    assert detail.atlas_images[0].is_cover is True


def test_local_storage_public_url():
    from app.core.config import Settings
    from app.services.storage.local import LocalStorageBackend

    settings = Settings(
        STORAGE_LOCAL_ROOT="./storage-test",
        STORAGE_PUBLIC_BASE_URL="http://127.0.0.1:8000/media",
    )
    backend = LocalStorageBackend(settings)
    assert backend.public_url("articles/x/y.png") == "http://127.0.0.1:8000/media/articles/x/y.png"


@pytest.mark.asyncio
async def test_media_upload_requires_admin(client):
    response = await client.post("/api/v1/media/upload")
    assert response.status_code == 401
