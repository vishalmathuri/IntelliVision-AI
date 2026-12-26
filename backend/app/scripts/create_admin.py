import asyncio
import os

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import AsyncSessionLocal
from app.models.user import User


async def main():
    email = os.environ.get("INITIAL_ADMIN_EMAIL", "").strip().lower()
    password = os.environ.get("INITIAL_ADMIN_PASSWORD", "")
    if not email or len(password) < 12:
        raise SystemExit(
            "Set INITIAL_ADMIN_EMAIL and INITIAL_ADMIN_PASSWORD (at least 12 characters)."
        )
    async with AsyncSessionLocal() as db:
        placeholder = (
            await db.execute(
                select(User).where(User.email == "legacy-owner@system.invalid")
            )
        ).scalar_one_or_none()
        existing = (
            await db.execute(select(User).where(User.email == email))
        ).scalar_one_or_none()
        if placeholder is not None:
            placeholder.email = email
            placeholder.password_hash = hash_password(password)
            placeholder.role = "admin"
            placeholder.is_active = True
        elif existing is not None:
            existing.password_hash = hash_password(password)
            existing.role = "admin"
            existing.is_active = True
        else:
            db.add(
                User(
                    email=email,
                    password_hash=hash_password(password),
                    role="admin",
                    is_active=True,
                )
            )
        await db.commit()
    print(f"Administrator account configured: {email}")


if __name__ == "__main__":
    asyncio.run(main())
