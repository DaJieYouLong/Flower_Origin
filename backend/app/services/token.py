from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import generate_token, hash_token
from app.models.user_token import TokenPurpose, UserToken


async def create_user_token(
    session: AsyncSession,
    *,
    user_id,
    purpose: TokenPurpose,
    ttl_hours: int,
) -> tuple[str, UserToken]:
    raw_token = generate_token()
    token = UserToken(
        user_id=user_id,
        token_hash=hash_token(raw_token),
        purpose=purpose,
        expires_at=datetime.now(UTC) + timedelta(hours=ttl_hours),
    )
    session.add(token)
    await session.flush()
    return raw_token, token


async def consume_user_token(
    session: AsyncSession,
    *,
    raw_token: str,
    purpose: TokenPurpose,
) -> UserToken | None:
    token_hash = hash_token(raw_token)
    result = await session.execute(
        select(UserToken).where(
            UserToken.token_hash == token_hash,
            UserToken.purpose == purpose,
            UserToken.used_at.is_(None),
            UserToken.expires_at > datetime.now(UTC),
        )
    )
    token = result.scalar_one_or_none()
    if token is None:
        return None
    token.used_at = datetime.now(UTC)
    await session.flush()
    return token
