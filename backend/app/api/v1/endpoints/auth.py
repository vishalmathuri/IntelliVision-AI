from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.security import (
    create_access_token,
    digest_token,
    hash_password,
    new_refresh_token,
    verify_password,
)
from app.db.session import get_db
from app.models.refresh_session import RefreshSession
from app.models.user import User
from app.schemas.auth import (
    AuthConfigRead,
    LoginRequest,
    RegisterRequest,
    TokenRead,
    UserRead,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])
COOKIE = "iv_refresh"


def set_cookie(response: Response, raw: str):
    response.set_cookie(
        COOKIE,
        raw,
        httponly=True,
        secure=settings.app_env == "production",
        samesite="lax",
        path=f"{settings.api_v1_prefix}/auth",
        max_age=settings.refresh_token_days * 86400,
    )


def trusted_origin(request: Request):
    origin = request.headers.get("origin")
    allowed = {x.rstrip("/") for x in settings.cors_origins}
    if not origin or origin.rstrip("/") not in allowed:
        raise HTTPException(
            status_code=403, detail="A trusted Origin header is required."
        )


async def issue(
    user: User, db: AsyncSession, response: Response, request: Request
) -> TokenRead:
    raw = new_refresh_token()
    db.add(
        RefreshSession(
            user_id=user.id,
            token_hash=digest_token(raw),
            expires_at=datetime.now(UTC) + timedelta(days=settings.refresh_token_days),
            user_agent=request.headers.get("user-agent", "")[:500],
        )
    )
    await db.commit()
    set_cookie(response, raw)
    return TokenRead(
        access_token=create_access_token(str(user.id), user.role),
        user=UserRead.model_validate(user),
    )


@router.get("/config", response_model=AuthConfigRead)
async def config():
    return AuthConfigRead(registration_enabled=settings.registration_enabled)


@router.post("/register", response_model=TokenRead, status_code=201)
async def register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    if not settings.registration_enabled:
        raise HTTPException(status_code=403, detail="Public registration is disabled.")
    email = payload.email.strip().lower()
    existing = await db.scalar(select(User).where(User.email == email))
    if existing:
        raise HTTPException(
            status_code=409, detail="An account with this email already exists."
        )
    user = User(
        email=email,
        password_hash=hash_password(payload.password),
        role="user",
        is_active=True,
    )
    db.add(user)
    await db.flush()
    return await issue(user, db, response, request)


@router.post("/login", response_model=TokenRead)
async def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    user = await db.scalar(
        select(User).where(User.email == payload.email.strip().lower())
    )
    if (
        user is None
        or not user.is_active
        or not verify_password(payload.password, user.password_hash)
    ):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    return await issue(user, db, response, request)


@router.post("/refresh", response_model=TokenRead)
async def refresh(
    request: Request, response: Response, db: AsyncSession = Depends(get_db)
):
    trusted_origin(request)
    raw = request.cookies.get(COOKIE)
    if not raw:
        raise HTTPException(status_code=401, detail="Refresh session missing.")
    session = await db.scalar(
        select(RefreshSession)
        .where(RefreshSession.token_hash == digest_token(raw))
        .with_for_update()
    )
    now = datetime.now(UTC)
    if session is None or session.revoked_at is not None or session.expires_at <= now:
        response.delete_cookie(COOKIE, path=f"{settings.api_v1_prefix}/auth")
        raise HTTPException(
            status_code=401, detail="Refresh session is invalid or expired."
        )
    user = await db.get(User, session.user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="User is inactive.")
    session.revoked_at = now
    await db.flush()
    return await issue(user, db, response, request)


@router.post("/logout", status_code=204)
async def logout(
    request: Request, response: Response, db: AsyncSession = Depends(get_db)
):
    trusted_origin(request)

    raw = request.cookies.get(COOKIE)
    if raw:
        session = await db.scalar(
            select(RefreshSession).where(RefreshSession.token_hash == digest_token(raw))
        )

        if session and session.revoked_at is None:
            session.revoked_at = datetime.now(UTC)
            await db.commit()

    response.delete_cookie(
        COOKIE,
        path=f"{settings.api_v1_prefix}/auth",
    )
    response.status_code = 204
    return response


@router.get("/me", response_model=UserRead)
async def me(user: User = Depends(get_current_user)):
    return UserRead.model_validate(user)
