import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.v1.router import api_v1_router, health_router
from app.core.config import get_settings
from app.core.limiter import limiter


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    if settings.storage_backend.lower() == "local":
        Path(settings.storage_local_root).mkdir(parents=True, exist_ok=True)
    yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="Flower Origin API",
        version="0.3.0",
        description="花卉知识网站 REST API（M3：媒体 + UGC 起步）",
        lifespan=lifespan,
        openapi_url="/openapi.json",
        docs_url="/docs" if settings.is_development else None,
        redoc_url="/redoc" if settings.is_development else None,
    )
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def attach_request_id(request: Request, call_next):
        request_id = request.headers.get("X-Request-Id") or str(uuid.uuid4())
        response: Response = await call_next(request)
        response.headers["X-Request-Id"] = request_id
        return response

    @app.get("/", include_in_schema=False)
    async def root() -> JSONResponse:
        return JSONResponse({"service": "flower-origin-api", "docs": "/docs"})

    app.include_router(health_router)
    app.include_router(api_v1_router, prefix="/api/v1")

    if settings.storage_backend.lower() == "local" and settings.is_development:
        storage_root = Path(settings.storage_local_root).resolve()
        storage_root.mkdir(parents=True, exist_ok=True)
        app.mount("/media", StaticFiles(directory=str(storage_root)), name="media")

    return app


app = create_app()
