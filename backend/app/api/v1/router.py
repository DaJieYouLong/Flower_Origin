from fastapi import APIRouter

from app.api.v1.endpoints import (
    articles,
    atlas,
    auth,
    browse,
    calendar,
    health,
    home,
    me,
    me_contributions,
    me_favorites,
    me_notes,
    media,
    reports,
    search,
)
from app.api.v1.endpoints.admin import home_featured as admin_home_featured
from app.api.v1.endpoints.admin import article_images as admin_article_images
from app.api.v1.endpoints.admin import articles as admin_articles
from app.api.v1.endpoints.admin import cache as admin_cache
from app.api.v1.endpoints.admin import dashboard as admin_dashboard

api_v1_router = APIRouter()
api_v1_router.include_router(auth.router)
api_v1_router.include_router(me.router)
api_v1_router.include_router(me_favorites.router)
api_v1_router.include_router(me_notes.router)
api_v1_router.include_router(me_contributions.router)
api_v1_router.include_router(reports.router)
api_v1_router.include_router(search.router)
api_v1_router.include_router(browse.router)
api_v1_router.include_router(calendar.router)
api_v1_router.include_router(articles.router)
api_v1_router.include_router(atlas.router)
api_v1_router.include_router(media.router)
api_v1_router.include_router(home.router)
api_v1_router.include_router(admin_articles.router)
api_v1_router.include_router(admin_home_featured.router)
api_v1_router.include_router(admin_article_images.router)
api_v1_router.include_router(admin_cache.router)
api_v1_router.include_router(admin_dashboard.router)

health_router = health.router
