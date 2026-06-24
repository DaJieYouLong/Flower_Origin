from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.deps import get_current_user
from app.core.security import clear_session_cookie
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import ChangePasswordRequest, DeleteAccountRequest
from app.schemas.user import UserPublic
from app.services import auth as auth_service

router = APIRouter(prefix="/me", tags=["me"])


@router.get("", response_model=UserPublic)
async def get_me(current_user: User = Depends(get_current_user)) -> UserPublic:
    return UserPublic.from_user(current_user)


@router.post("/password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    body: ChangePasswordRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    current_user: User = Depends(get_current_user),
) -> None:
    try:
        await auth_service.change_password(
            db,
            user=current_user,
            old_password=body.old_password,
            new_password=body.new_password,
            settings=settings,
        )
    except auth_service.AuthError as exc:
        auth_service.raise_auth_error(exc)


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    body: DeleteAccountRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    current_user: User = Depends(get_current_user),
) -> None:
    if not body.confirm:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="confirm_required")
    try:
        await auth_service.delete_account(db, user=current_user, password=body.password)
    except auth_service.AuthError as exc:
        auth_service.raise_auth_error(exc)
    clear_session_cookie(response, settings)
