"""Script to create an admin user."""
import asyncio
import sys
sys.path.insert(0, ".")

from app.database import async_session, init_db
from app.models import User
from app.models.enums import UserRole
from app.core.security import hash_password


async def create_admin(email: str, password: str, full_name: str):
    await init_db()

    async with async_session() as session:
        existing = await session.get(User, 1)
        from sqlalchemy import select
        result = await session.execute(select(User).where(User.email == email))
        if result.scalar_one_or_none():
            print(f"User with email '{email}' already exists.")
            return

        admin = User(
            email=email,
            hashed_password=hash_password(password),
            full_name=full_name,
            role=UserRole.ADMIN,
        )
        session.add(admin)
        await session.commit()
        print(f"Admin user '{email}' created successfully.")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python scripts/create_admin.py <email> <password> <full_name>")
        print("Example: python scripts/create_admin.py admin@example.com secret123 'Admin User'")
        sys.exit(1)

    email, password, full_name = sys.argv[1], sys.argv[2], sys.argv[3]
    asyncio.run(create_admin(email, password, full_name))
