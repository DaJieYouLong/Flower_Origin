from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.security import (
    create_access_token,
    hash_password,
    normalize_email,
    verify_password,
)
from sqlalchemy import delete, update

from app.models.contribution import Contribution, ContributionState
from app.models.report import Report
from app.models.user import User, UserRole
from app.models.user_token import TokenPurpose
from app.services import mail as mail_service
from app.services import token as token_service
from app.services import user as user_service


class AuthError(Exception):
    def __init__(self, detail: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        self.detail = detail
        self.status_code = status_code


async def register_user(
    session: AsyncSession,
    *,
    email: str,
    password: str,
    settings: Settings,
) -> tuple[User, str]:
    if len(password) < settings.password_min_length:
        raise AuthError("password_too_short", status.HTTP_422_UNPROCESSABLE_ENTITY)

    normalized = normalize_email(email)
    user = User(
        email=normalized,
        password_hash=hash_password(password),
        role=UserRole.user,
    )
    session.add(user)
    try:
        await session.flush()
    except IntegrityError as exc:
        await session.rollback()
        raise AuthError("email_already_registered", status.HTTP_409_CONFLICT) from exc

    raw_token, _ = await token_service.create_user_token(
        session,
        user_id=user.id,
        purpose=TokenPurpose.verify_email,
        ttl_hours=72,
    )
    verify_url = f"{settings.site_base_url.rstrip('/')}/auth/verify-email?token={raw_token}"
    mail_service.send_verification_email(
        to_email=user.email,
        verify_url=verify_url,
        settings=settings,
    )
    await session.commit()
    await session.refresh(user)
    return user, create_access_token(
        user_id=user.id,
        role=user.role,
        token_version=user.token_version,
        settings=settings,
    )


async def login_user(
    session: AsyncSession,
    *,
    email: str,
    password: str,
    settings: Settings,
) -> tuple[User, str]:
    user = await user_service.get_user_by_email(session, email)
    if user is None or not verify_password(user.password_hash, password):
        raise AuthError("invalid_credentials", status.HTTP_401_UNAUTHORIZED)
    if user.is_banned:
        raise AuthError("account_banned", status.HTTP_403_FORBIDDEN)

    return user, create_access_token(
        user_id=user.id,
        role=user.role,
        token_version=user.token_version,
        settings=settings,
    )


async def logout_user(session: AsyncSession, user: User) -> None:
    await user_service.bump_token_version(session, user)


async def verify_email(session: AsyncSession, *, raw_token: str) -> None:
    token = await token_service.consume_user_token(
        session,
        raw_token=raw_token,
        purpose=TokenPurpose.verify_email,
    )
    if token is None:
        raise AuthError("invalid_or_expired_token", status.HTTP_400_BAD_REQUEST)

    user = await user_service.get_user_by_id(session, token.user_id)
    if user is None:
        raise AuthError("invalid_or_expired_token", status.HTTP_400_BAD_REQUEST)

    from datetime import UTC, datetime

    user.email_verified_at = datetime.now(UTC)
    await session.commit()


async def request_password_reset(
    session: AsyncSession,
    *,
    email: str,
    settings: Settings,
) -> None:
    user = await user_service.get_user_by_email(session, email)
    if user is None:
        return

    raw_token, _ = await token_service.create_user_token(
        session,
        user_id=user.id,
        purpose=TokenPurpose.reset_password,
        ttl_hours=1,
    )
    reset_url = f"{settings.site_base_url.rstrip('/')}/reset-password?token={raw_token}"
    mail_service.send_reset_password_email(
        to_email=user.email,
        reset_url=reset_url,
        settings=settings,
    )
    await session.commit()


async def reset_password(
    session: AsyncSession,
    *,
    raw_token: str,
    new_password: str,
    settings: Settings,
) -> None:
    if len(new_password) < settings.password_min_length:
        raise AuthError("password_too_short", status.HTTP_422_UNPROCESSABLE_ENTITY)

    token = await token_service.consume_user_token(
        session,
        raw_token=raw_token,
        purpose=TokenPurpose.reset_password,
    )
    if token is None:
        raise AuthError("invalid_or_expired_token", status.HTTP_400_BAD_REQUEST)

    user = await user_service.get_user_by_id(session, token.user_id)
    if user is None:
        raise AuthError("invalid_or_expired_token", status.HTTP_400_BAD_REQUEST)

    user.password_hash = hash_password(new_password)
    user.token_version += 1
    await session.commit()


async def change_password(
    session: AsyncSession,
    *,
    user: User,
    old_password: str,
    new_password: str,
    settings: Settings,
) -> None:
    if len(new_password) < settings.password_min_length:
        raise AuthError("password_too_short", status.HTTP_422_UNPROCESSABLE_ENTITY)
    if not verify_password(user.password_hash, old_password):
        raise AuthError("invalid_credentials", status.HTTP_401_UNAUTHORIZED)

    user.password_hash = hash_password(new_password)
    user.token_version += 1
    await session.commit()
    await session.refresh(user)


async def delete_account(
    session: AsyncSession,
    *,
    user: User,
    password: str,
) -> None:
    if user.role == UserRole.admin:
        raise AuthError("admin_delete_forbidden", status.HTTP_403_FORBIDDEN)
    if not verify_password(user.password_hash, password):
        raise AuthError("invalid_credentials", status.HTTP_401_UNAUTHORIZED)

    await session.execute(
        delete(Contribution).where(
            Contribution.submitter_id == user.id,
            Contribution.state.in_(
                [ContributionState.pending_review, ContributionState.rejected],
            ),
        ),
    )
    await session.execute(
        update(Contribution)
        .where(
            Contribution.submitter_id == user.id,
            Contribution.state == ContributionState.approved,
        )
        .values(submitter_id=None),
    )
    await session.execute(
        update(Report).where(Report.reporter_id == user.id).values(reporter_id=None),
    )
    await session.delete(user)
    await session.commit()


def raise_auth_error(exc: AuthError) -> None:
    raise HTTPException(status_code=exc.status_code, detail=exc.detail)
