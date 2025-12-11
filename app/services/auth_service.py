from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import UnauthorizedError, ConflictError
from app.core.security import hash_password, verify_password, create_access_token
from app.models import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, Token


class AuthService:
    def __init__(self, session: AsyncSession):
        self.repo = UserRepository(session)

    async def register(self, data: UserCreate) -> User:
        existing = await self.repo.get_by_email(data.email)
        if existing:
            raise ConflictError("Email already registered")

        user_data = {
            "email": data.email,
            "hashed_password": hash_password(data.password),
            "full_name": data.full_name,
        }
        return await self.repo.create(user_data)

    async def login(self, email: str, password: str) -> Token:
        user = await self.repo.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Invalid email or password")

        if not user.is_active:
            raise UnauthorizedError("User account is disabled")

        access_token = create_access_token({"sub": str(user.id), "role": user.role.value})
        return Token(access_token=access_token)
