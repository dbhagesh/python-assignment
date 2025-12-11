from fastapi import APIRouter

from app.api.deps import CurrentUser, AdminUser, DbSession
from app.schemas.user import UserResponse, UserUpdate
from app.services.user_service import UserService

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(current_user: CurrentUser):
    return current_user


@router.get("", response_model=list[UserResponse])
async def list_users(
    session: DbSession,
    admin: AdminUser,
    skip: int = 0,
    limit: int = 100,
):
    service = UserService(session)
    return await service.get_all(skip, limit)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, session: DbSession, current_user: CurrentUser):
    service = UserService(session)
    return await service.get(user_id)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    data: UserUpdate,
    session: DbSession,
    admin: AdminUser,
):
    service = UserService(session)
    return await service.update(user_id, data)
