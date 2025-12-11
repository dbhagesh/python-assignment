from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserUpdate


class UserService:
    def __init__(self, session: AsyncSession):
        self.repo = UserRepository(session)

    async def get(self, id: int) -> User:
        user = await self.repo.get_by_id(id)
        if not user:
            raise NotFoundError("User not found")
        return user

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[User]:
        return await self.repo.get_all(skip, limit)

    async def update(self, id: int, data: UserUpdate) -> User:
        user = await self.repo.update(id, data.model_dump(exclude_unset=True))
        if not user:
            raise NotFoundError("User not found")
        return user
