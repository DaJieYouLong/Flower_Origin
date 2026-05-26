from fastapi import APIRouter, Depends, Request, Response, status

from app.core.limiter import limiter
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.deps import get_current_user
from app.core.security import clear_session_cookie, set_session_cookie
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    VerifyEmailRequest,
)
from app.schemas.user import UserPublic
from app.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserPublic)
@limiter.limit("3/hour")
async def register(
    request: Request,
    body: RegisterRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> UserPublic:
    try:
        user, token = await auth_service.register_user(
            db,
            email=body.email,
            password=body.password,
            settings=settings,
        )
    except auth_service.AuthError as exc:
        auth_service.raise_auth_error(exc)

    set_session_cookie(response, token, settings)
    return UserPublic.from_user(user)


@router.post("/login", response_model=UserPublic)
@limiter.limit("5/15minutes")
async def login(
    request: Request,
    body: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> UserPublic:
    try:
        user, token = await auth_service.login_user(
            db,
            email=body.email,
            password=body.password,
            settings=settings,
        )
    except auth_service.AuthError as exc:
        auth_service.raise_auth_error(exc)

    set_session_cookie(response, token, settings)
    return UserPublic.from_user(user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    response: Response,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    current_user: User = Depends(get_current_user),
) -> None:
    await auth_service.logout_user(db, current_user)
    clear_session_cookie(response, settings)


@router.post("/verify-email", status_code=status.HTTP_204_NO_CONTENT)
async def verify_email(
    body: VerifyEmailRequest,
    db: AsyncSession = Depends(get_db),
) -> None:
    try:
        await auth_service.verify_email(db, raw_token=body.token)
    except auth_service.AuthError as exc:
        auth_service.raise_auth_error(exc)


@router.post("/forgot-password", status_code=status.HTTP_202_ACCEPTED)
@limiter.limit("3/hour")
async def forgot_password(
    request: Request,
    body: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> None:
    await auth_service.request_password_reset(db, email=body.email, settings=settings)


@router.post("/reset-password", status_code=status.HTTP_204_NO_CONTENT)
async def reset_password(
    body: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> None:
    try:
        await auth_service.reset_password(
            db,
            raw_token=body.token,
            new_password=body.new_password,
            settings=settings,
        )
    except auth_service.AuthError as exc:
        auth_service.raise_auth_error(exc)
