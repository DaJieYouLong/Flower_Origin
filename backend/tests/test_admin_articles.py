import pytest


def test_article_detail_disclaimer_anchor():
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
        care = {}
        sources = []
        aliases = []
        tags = []
        created_at = datetime.now(UTC)
        updated_at = datetime.now(UTC)

    enabled = ArticleDetail.from_article(FakeArticle(), disclaimer_anchor=True)
    disabled = ArticleDetail.from_article(FakeArticle(), disclaimer_anchor=False)
    assert enabled.disclaimer_anchor is True
    assert disabled.disclaimer_anchor is False


@pytest.mark.asyncio
async def test_admin_update_slug_writes_redirect(monkeypatch):
    from uuid import uuid4

    from app.models.article import ArticleStatus
    from app.services import admin_article as admin_article_service

    article_id = uuid4()
    redirects: list[tuple[str, str]] = []

    class FakeArticle:
        def __init__(self) -> None:
            self.id = article_id
            self.slug = "old-slug"
            self.title_zh = "标题"
            self.body_zh = "正文"
            self.status = ArticleStatus.draft
            self.summary_zh = None
            self.family_zh = None
            self.genus_zh = None
            self.scientific_name = None
            self.care = {}
            self.sources = []
            self.aliases = []

    article = FakeArticle()

    class FakeSession:
        async def commit(self) -> None:
            return None

        async def rollback(self) -> None:
            return None

        async def refresh(self, _obj) -> None:
            return None

        async def execute(self, _stmt):
            class Result:
                def scalar_one_or_none(self):
                    return None

            return Result()

        async def flush(self) -> None:
            return None

    async def fake_get_article_by_id(_session, _article_id):
        return article

    async def fake_record_redirect(_session, *, article, old_slug, new_slug):
        redirects.append((old_slug, new_slug))

    monkeypatch.setattr(admin_article_service, "get_article_by_id", fake_get_article_by_id)
    monkeypatch.setattr(admin_article_service, "_record_slug_redirect", fake_record_redirect)

    from app.core.config import Settings

    settings = Settings()
    session = FakeSession()
    await admin_article_service.update_article(
        session,
        article,
        slug="new-slug",
        title_zh=None,
        body_zh=None,
        status=None,
        settings=settings,
    )

    assert article.slug == "new-slug"
    assert redirects == [("old-slug", "new-slug")]
