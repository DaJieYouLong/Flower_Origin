from fastapi import APIRouter

from app.api.v1.endpoints import articles, health

api_v1_router = APIRouter()
api_v1_router.include_router(articles.router)

health_router = health.router
