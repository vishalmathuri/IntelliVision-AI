from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from uuid import uuid4

import jwt
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.api.deps import get_admin_user, get_current_user
from app.core.config import settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    digest_token,
    hash_password,
    new_refresh_token,
    verify_password,
)


@pytest.fixture
def test_secret(monkeypatch):
    monkeypatch.setattr(
        settings,
        "jwt_secret",
        "test-only-secret-that-is-long-enough-for-authentication-tests",
    )


def test_password_hash_and_verification():
    password = "Strong-Test-Password-123!"
    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("Wrong-Password", hashed)


def test_disabled_password_hash_is_rejected():
    assert not verify_password("anything", "!disabled!legacy")


def test_access_token_contains_expected_claims(test_secret):
    user_id = str(uuid4())

    token = create_access_token(user_id, "user")
    payload = decode_access_token(token)

    assert payload["sub"] == user_id
    assert payload["role"] == "user"
    assert payload["exp"] > payload["iat"]


def test_expired_access_token_is_rejected(test_secret):
    token = jwt.encode(
        {
            "sub": str(uuid4()),
            "iat": datetime.now(UTC) - timedelta(minutes=10),
            "exp": datetime.now(UTC) - timedelta(minutes=5),
        },
        settings.jwt_secret,
        algorithm="HS256",
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_access_token_with_wrong_secret_is_rejected(test_secret):
    token = jwt.encode(
        {"sub": str(uuid4()), "exp": datetime.now(UTC) + timedelta(minutes=5)},
        "a-different-secret-that-is-not-the-configured-one",
        algorithm="HS256",
    )

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)


def test_refresh_tokens_are_random_and_hashed():
    first = new_refresh_token()
    second = new_refresh_token()

    assert first != second
    assert digest_token(first) != first
    assert digest_token(first) == digest_token(first)
    assert digest_token(first) != digest_token(second)


@pytest.mark.asyncio
async def test_current_user_accepts_valid_active_user(test_secret):
    user_id = uuid4()
    user = SimpleNamespace(id=user_id, is_active=True, role="user")
    db = SimpleNamespace(get=lambda model, key: _return_user(user, key))

    token = create_access_token(str(user_id), "user")
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )

    result = await get_current_user(credentials=credentials, db=db)

    assert result is user


async def _return_user(user, requested_id):
    return user if requested_id == user.id else None


@pytest.mark.asyncio
async def test_current_user_rejects_missing_credentials():
    db = SimpleNamespace(get=None)

    with pytest.raises(HTTPException) as exc:
        await get_current_user(credentials=None, db=db)

    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_current_user_rejects_invalid_token(test_secret):
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="not-a-valid-token",
    )

    with pytest.raises(HTTPException) as exc:
        await get_current_user(credentials=credentials, db=None)

    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_current_user_rejects_inactive_user(test_secret):
    user_id = uuid4()
    user = SimpleNamespace(id=user_id, is_active=False, role="user")
    db = SimpleNamespace(get=lambda model, key: _return_user(user, key))

    token = create_access_token(str(user_id), "user")
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )

    with pytest.raises(HTTPException) as exc:
        await get_current_user(credentials=credentials, db=db)

    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_admin_dependency_rejects_regular_user():
    user = SimpleNamespace(role="user")

    with pytest.raises(HTTPException) as exc:
        await get_admin_user(user=user)

    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_admin_dependency_accepts_admin():
    user = SimpleNamespace(role="admin")

    result = await get_admin_user(user=user)

    assert result is user
