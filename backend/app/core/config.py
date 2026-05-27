from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: str = Field(default="development", alias="ENVIRONMENT")
    database_url: str = Field(
        default="postgresql+asyncpg://flower:flower@127.0.0.1:5433/flower",
        alias="DATABASE_URL",
    )
    allowed_origins: str = Field(
        default="http://localhost:3000,http://127.0.0.1:3000",
        alias="ALLOWED_ORIGINS",
    )
    jwt_secret: str = Field(default="CHANGE_ME", alias="JWT_SECRET")
    jwt_cookie_name: str = Field(default="session", alias="JWT_COOKIE_NAME")
    jwt_expire_hours: int = Field(default=24, alias="JWT_EXPIRE_HOURS")
    mail_backend: str = Field(default="console", alias="MAIL_BACKEND")
    site_base_url: str = Field(default="http://127.0.0.1:3000", alias="SITE_BASE_URL")
    password_min_length: int = Field(default=8, alias="PASSWORD_MIN_LENGTH")
    article_body_zh_max_chars: int = Field(default=80_000, alias="ARTICLE_BODY_ZH_MAX_CHARS")
    article_sources_max_count: int = Field(default=30, alias="ARTICLE_SOURCES_MAX_COUNT")
    article_disclaimer_enabled: bool = Field(default=True, alias="ARTICLE_DISCLAIMER_ENABLED")
    contribution_payload_max_bytes: int = Field(default=256_000, alias="CONTRIBUTION_PAYLOAD_MAX_BYTES")
    contribution_daily_limit: int = Field(default=10, alias="CONTRIBUTION_DAILY_LIMIT")
    report_description_max_chars: int = Field(default=2_000, alias="REPORT_DESCRIPTION_MAX_CHARS")
    reports_daily_limit: int = Field(default=20, alias="REPORTS_DAILY_LIMIT")
    article_images_max_count: int = Field(default=24, alias="ARTICLE_IMAGES_MAX_COUNT")
    article_image_max_bytes: int = Field(default=8_388_608, alias="ARTICLE_IMAGE_MAX_BYTES")
    article_image_allowed_mime: str = Field(
        default="image/jpeg,image/png,image/webp",
        alias="ARTICLE_IMAGE_ALLOWED_MIME",
    )
    storage_backend: str = Field(default="local", alias="STORAGE_BACKEND")
    storage_local_root: str = Field(default="./storage", alias="STORAGE_LOCAL_ROOT")
    storage_public_base_url: str = Field(
        default="http://127.0.0.1:8000/media",
        alias="STORAGE_PUBLIC_BASE_URL",
    )
    purge_webhook_url: str = Field(default="", alias="PURGE_WEBHOOK_URL")
    purge_webhook_secret: str = Field(default="", alias="PURGE_WEBHOOK_SECRET")
    purge_force_in_dev: bool = Field(default=False, alias="PURGE_FORCE_IN_DEV")
    cloudflare_zone_id: str = Field(default="", alias="CLOUDFLARE_ZONE_ID")
    cloudflare_api_token: str = Field(default="", alias="CLOUDFLARE_API_TOKEN")

    @property
    def allowed_image_mimes(self) -> set[str]:
        return {mime.strip() for mime in self.article_image_allowed_mime.split(",") if mime.strip()}

    @property
    def is_development(self) -> bool:
        return self.environment.lower() in {"development", "dev", "local"}

    @property
    def is_production(self) -> bool:
        return self.environment.lower() in {"production", "prod"}

    @property
    def is_staging(self) -> bool:
        return self.environment.lower() in {"staging", "stage"}

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
