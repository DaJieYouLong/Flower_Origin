import logging
from dataclasses import dataclass
from uuid import UUID

import httpx

from app.core.config import Settings
from app.schemas.admin_article import PurgeArticleResponse

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PurgeOutcome:
    status_code: int
    body: PurgeArticleResponse


def _nitro_purge_configured(settings: Settings) -> bool:
    if not settings.purge_webhook_secret.strip():
        return False
    if settings.is_development and not settings.purge_force_in_dev:
        return False
    return True


def _cloudflare_purge_configured(settings: Settings) -> bool:
    return bool(settings.cloudflare_zone_id.strip() and settings.cloudflare_api_token.strip())


def is_purge_configured(settings: Settings) -> bool:
    return _nitro_purge_configured(settings) or _cloudflare_purge_configured(settings)


def resolve_purge_webhook_url(settings: Settings) -> str:
    if settings.purge_webhook_url.strip():
        return settings.purge_webhook_url.strip().rstrip("/")
    return f"{settings.site_base_url.rstrip('/')}/api/internal/purge-article"


def resolve_public_article_url(settings: Settings, slug: str) -> str:
    return f"{settings.site_base_url.rstrip('/')}/p/{slug}"


async def _purge_nitro_webhook(settings: Settings, slug: str) -> bool:
    if not _nitro_purge_configured(settings):
        return False

    url = resolve_purge_webhook_url(settings)
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "X-Purge-Secret": settings.purge_webhook_secret,
    }

    try:
        async with httpx.AsyncClient(timeout=10.0, trust_env=False) as client:
            response = await client.post(url, json={"slug": slug}, headers=headers)
        response.raise_for_status()
    except httpx.HTTPError as exc:
        logger.warning("ISR purge webhook failed: slug=%s url=%s error=%s", slug, url, exc)
        return False

    logger.info("ISR purge webhook ok: slug=%s url=%s", slug, url)
    return True


async def _purge_cloudflare_cache(settings: Settings, slug: str) -> bool:
    if not _cloudflare_purge_configured(settings):
        return False

    target_url = resolve_public_article_url(settings, slug)
    api_url = (
        f"https://api.cloudflare.com/client/v4/zones/{settings.cloudflare_zone_id.strip()}/purge_cache"
    )
    headers = {
        "Authorization": f"Bearer {settings.cloudflare_api_token.strip()}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(api_url, headers=headers, json={"files": [target_url]})
        response.raise_for_status()
        payload = response.json()
        if not payload.get("success", False):
            logger.warning("Cloudflare purge rejected: slug=%s body=%s", slug, payload)
            return False
    except httpx.HTTPError as exc:
        logger.warning("Cloudflare purge failed: slug=%s error=%s", slug, exc)
        return False

    logger.info("Cloudflare purge ok: slug=%s url=%s", slug, target_url)
    return True


async def purge_article_cache(
    *,
    settings: Settings,
    slug: str,
    article_id: UUID | None,
) -> PurgeOutcome:
    if not is_purge_configured(settings):
        logger.info(
            "ISR purge skipped (not configured): slug=%s article_id=%s env=%s",
            slug,
            article_id,
            settings.environment,
        )
        return PurgeOutcome(
            status_code=501,
            body=PurgeArticleResponse(
                status="not_implemented",
                message="purge_not_configured",
                slug=slug,
                article_id=article_id,
            ),
        )

    nitro_ok = await _purge_nitro_webhook(settings, slug)
    cloudflare_ok = await _purge_cloudflare_cache(settings, slug)

    if nitro_ok or cloudflare_ok:
        return PurgeOutcome(
            status_code=200,
            body=PurgeArticleResponse(
                status="ok",
                message="purge_requested",
                slug=slug,
                article_id=article_id,
            ),
        )

    return PurgeOutcome(
        status_code=502,
        body=PurgeArticleResponse(
            status="error",
            message="purge_webhook_failed",
            slug=slug,
            article_id=article_id,
        ),
    )


async def maybe_purge_home(*, settings: Settings) -> None:
    """首页槽位保存后 best-effort 失效 `/` 缓存。"""
    try:
        outcome = await purge_home_cache(settings=settings)
        if outcome.status_code not in {200, 501}:
            logger.warning(
                "home purge incomplete: status=%s message=%s",
                outcome.status_code,
                outcome.body.message,
            )
    except Exception:
        logger.exception("home purge failed")


async def purge_home_cache(*, settings: Settings) -> PurgeOutcome:
    if not is_purge_configured(settings):
        return PurgeOutcome(
            status_code=501,
            body=PurgeArticleResponse(
                status="not_implemented",
                message="purge_not_configured",
                slug=None,
                article_id=None,
            ),
        )

    nitro_ok = await _purge_nitro_home_webhook(settings)
    cloudflare_ok = await _purge_cloudflare_home_cache(settings)

    if nitro_ok or cloudflare_ok:
        return PurgeOutcome(
            status_code=200,
            body=PurgeArticleResponse(
                status="ok",
                message="purge_home_requested",
                slug=None,
                article_id=None,
            ),
        )

    return PurgeOutcome(
        status_code=502,
        body=PurgeArticleResponse(
            status="error",
            message="purge_home_webhook_failed",
            slug=None,
            article_id=None,
        ),
    )


async def _purge_nitro_home_webhook(settings: Settings) -> bool:
    if not _nitro_purge_configured(settings):
        return False

    base = resolve_purge_webhook_url(settings)
    url = base.replace("/purge-article", "/purge-home")
    if url == base:
        url = f"{settings.site_base_url.rstrip('/')}/api/internal/purge-home"

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "X-Purge-Secret": settings.purge_webhook_secret,
    }

    try:
        async with httpx.AsyncClient(timeout=10.0, trust_env=False) as client:
            response = await client.post(url, json={}, headers=headers)
        response.raise_for_status()
    except httpx.HTTPError as exc:
        logger.warning("ISR purge-home webhook failed: url=%s error=%s", url, exc)
        return False

    logger.info("ISR purge-home webhook ok: url=%s", url)
    return True


async def _purge_cloudflare_home_cache(settings: Settings) -> bool:
    if not _cloudflare_purge_configured(settings):
        return False

    target_url = f"{settings.site_base_url.rstrip('/')}/"
    api_url = (
        f"https://api.cloudflare.com/client/v4/zones/{settings.cloudflare_zone_id.strip()}/purge_cache"
    )
    headers = {
        "Authorization": f"Bearer {settings.cloudflare_api_token.strip()}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(api_url, headers=headers, json={"files": [target_url]})
        response.raise_for_status()
        payload = response.json()
        if not payload.get("success", False):
            logger.warning("Cloudflare purge-home rejected: body=%s", payload)
            return False
    except httpx.HTTPError as exc:
        logger.warning("Cloudflare purge-home failed: error=%s", exc)
        return False

    logger.info("Cloudflare purge-home ok: url=%s", target_url)
    return True


async def maybe_purge_article(
    *,
    settings: Settings,
    slug: str,
    article_id: UUID | None = None,
) -> None:
    """发布后 best-effort 失效缓存；失败只记日志，不影响主流程（FR-ADM-05）。"""
    try:
        outcome = await purge_article_cache(settings=settings, slug=slug, article_id=article_id)
        if outcome.status_code not in {200, 501}:
            logger.warning(
                "auto purge incomplete: slug=%s status=%s message=%s",
                slug,
                outcome.status_code,
                outcome.body.message,
            )
    except Exception:
        logger.exception("auto purge failed: slug=%s", slug)
