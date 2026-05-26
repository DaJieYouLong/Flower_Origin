"""M1 种子：插入 role=admin 的 bootstrap 管理员。"""

from __future__ import annotations

import asyncio
import os

from sqlalchemy import select

from app.core.security import hash_password, normalize_email
from app.db.session import AsyncSessionLocal
from app.models.user import User, UserRole

DEFAULT_ADMIN_EMAIL = "admin@example.com"
DEFAULT_ADMIN_PASSWORD = "ChangeMeAdmin123!"


async def seed() -> None:
    email = normalize_email(os.getenv("ADMIN_SEED_EMAIL", DEFAULT_ADMIN_EMAIL))
    password = os.getenv("ADMIN_SEED_PASSWORD", DEFAULT_ADMIN_PASSWORD)

    async with AsyncSessionLocal() as session:
        existing = await session.scalar(select(User).where(User.email == email))
        if existing is not None:
            print(f"skip: admin user email={email!r} already exists")
            return

        user = User(
            email=email,
            password_hash=hash_password(password),
            role=UserRole.admin,
            display_name="站点管理员",
        )
        from datetime import UTC, datetime

        user.email_verified_at = datetime.now(UTC)
        session.add(user)
        await session.commit()
        print(f"seeded: admin email={email!r} id={user.id}")
        print("      password from ADMIN_SEED_PASSWORD or default ChangeMeAdmin123!")


def main() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    main()
