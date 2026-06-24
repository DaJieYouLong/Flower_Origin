from typing import Any


def resolve_article_cover_url(article: Any) -> str | None:
    """从已加载的 article.images 解析封面 public_url（优先 is_cover）。"""
    images = getattr(article, "images", None) or []
    for row in images:
        if getattr(row, "is_cover", False) and getattr(row, "public_url", None):
            return row.public_url
    for row in images:
        if getattr(row, "public_url", None):
            return row.public_url
    return None
