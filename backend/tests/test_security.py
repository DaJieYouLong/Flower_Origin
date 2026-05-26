from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import pytest

from app.core.config import Settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    hash_token,
    normalize_email,
    verify_password,
)
from app.models.user import User, UserRole


def test_normalize_email():
    assert normalize_email("  User@Example.COM ") == "user@example.com"


def test_password_hash_roundtrip():
    hashed = hash_password("secret-pass")
    assert verify_password(hashed, "secret-pass")
    assert not verify_password(hashed, "wrong-pass")


def test_token_hash_is_deterministic():
    assert hash_token("abc") == hash_token("abc")
    assert hash_token("abc") != hash_token("def")


def test_jwt_contains_role_and_version():
    settings = Settings(JWT_SECRET="test-secret-key-for-jwt")
    user_id = uuid4()
    token = create_access_token(
        user_id=user_id,
        role=UserRole.admin,
        token_version=3,
        settings=settings,
    )
    payload = decode_access_token(token, settings)
    assert payload["sub"] == str(user_id)
    assert payload["role"] == "admin"
    assert payload["ver"] == 3


def test_jwt_rejects_tampered_token():
    settings = Settings(JWT_SECRET="test-secret-key-for-jwt")
    token = create_access_token(
        user_id=uuid4(),
        role=UserRole.user,
        token_version=1,
        settings=settings,
    )
    with pytest.raises(jwt.PyJWTError):
        decode_access_token(token + "x", settings)


def test_jwt_rejects_expired_token():
    settings = Settings(JWT_SECRET="test-secret-key-for-jwt", JWT_EXPIRE_HOURS=0)
    token = jwt.encode(
        {
            "sub": str(uuid4()),
            "role": "user",
            "ver": 1,
            "exp": datetime.now(UTC) - timedelta(seconds=1),
        },
        settings.jwt_secret,
        algorithm="HS256",
    )
    with pytest.raises(jwt.PyJWTError):
        decode_access_token(token, settings)
