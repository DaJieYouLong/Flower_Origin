import uuid
from types import SimpleNamespace

import pytest

from app.core.config import get_settings
from app.models.article import ArticleStatus
from app.models.home_featured_slot import HomeFeaturedSlot
from app.services.home_featured import resolve_slot_public


def _article(**kwargs):
    defaults = {
        "id": uuid.uuid4(),
        "slug": "demo-lian",
        "title_zh": "莲",
        "status": ArticleStatus.published,
        "summary_zh": "摘要",
        "family_zh": "睡莲科",
        "care": {"light": "全日照", "hardiness_zone": "南方"},
        "images": [],
    }
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


def test_resolve_slot_public_uses_overrides():
    settings = get_settings()
    article = _article()
    slot = HomeFeaturedSlot(
        article_id=article.id,
        sort_order=0,
        is_enabled=True,
        display_name_zh=None,
        epigraph_zh="  在泥里扎根  ",
        floriography_zh="高洁",
        whisper_zh=None,
        persona_zh="我是一朵莲",
        habit_whisper_zh=None,
        region_whisper_zh=None,
        cta_label_zh=None,
        cover_object_key=None,
        cover_alt_zh=None,
        cover_fallback_css=None,
        cover_focal_point="center",
    )
    slot.article = article

    public = resolve_slot_public(slot, article, settings=settings)
    assert public is not None
    assert public.display_name_zh == "莲"
    assert public.epigraph_zh == "在泥里扎根"
    assert public.floriography_zh == "高洁"
    assert public.habit_whisper_zh == "全日照"
    assert public.cta_label_zh == "阅读条目"


def test_resolve_slot_public_skips_unpublished():
    settings = get_settings()
    article = _article(status=ArticleStatus.draft)
    slot = HomeFeaturedSlot(
        article_id=article.id,
        sort_order=0,
        is_enabled=True,
        cover_focal_point="center",
    )
    assert resolve_slot_public(slot, article, settings=settings) is None
