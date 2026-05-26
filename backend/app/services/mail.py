import logging

from app.core.config import Settings

logger = logging.getLogger(__name__)


def send_verification_email(*, to_email: str, verify_url: str, settings: Settings) -> None:
    if settings.mail_backend == "console":
        logger.info(
            "[mail:verify_email] to=%s url=%s",
            to_email,
            verify_url,
        )
        return
    logger.warning("unsupported mail backend: %s", settings.mail_backend)


def send_reset_password_email(*, to_email: str, reset_url: str, settings: Settings) -> None:
    if settings.mail_backend == "console":
        logger.info(
            "[mail:reset_password] to=%s url=%s",
            to_email,
            reset_url,
        )
        return
    logger.warning("unsupported mail backend: %s", settings.mail_backend)
