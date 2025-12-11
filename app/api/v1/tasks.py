from fastapi import APIRouter, Query

from app.api.deps import CurrentUser, DbSession
from app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    TaskDetailResponse,
    BulkTaskUpdate,
    AddDependencyRequest,
    AddAssigneeRequest,
)
from app.schemas.filters import TaskFilter
from app.services.task_service import TaskService

router = APIRouter()


@router.get("", response_model=list[TaskResponse])
async def list_tasks(
    session: DbSession,
    current_user: CurrentUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
):
    service = TaskService(session)
    return await service.get_all(skip, limit)


@router.post("", response_model=TaskDetailResponse, status_code=201)
async def create_task(
    data: TaskCreate,
    session: DbSession,
    current_user: CurrentUser,
):
    service = TaskService(session)
    return await service.create(data, current_user.id)


@router.get("/{task_id}", response_model=TaskDetailResponse)
async def get_task(task_id: int, session: DbSession, current_user: CurrentUser):
    service = TaskService(session)
    return await service.get(task_id)


@router.patch("/{task_id}", response_model=TaskDetailResponse)
async def update_task(
    task_id: int,
    data: TaskUpdate,
    session: DbSession,
    current_user: CurrentUser,
):
    service = TaskService(session)
    return await service.update(task_id, data, current_user)


@router.delete("/{task_id}", status_code=204)
async def delete_task(
    task_id: int,
    session: DbSession,
    current_user: CurrentUser,
):
    service = TaskService(session)
    await service.delete(task_id, current_user)


@router.post("/filter", response_model=list[TaskResponse])
async def filter_tasks(
    filters: TaskFilter,
    session: DbSession,
    current_user: CurrentUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
):
    service = TaskService(session)
    return await service.get_all(skip, limit, filters)


@router.patch("/bulk/update", response_model=list[TaskResponse])
async def bulk_update_tasks(
    data: BulkTaskUpdate,
    session: DbSession,
    current_user: CurrentUser,
):
    service = TaskService(session)
    return await service.bulk_update(data, current_user)


@router.post("/{task_id}/assignees", status_code=201)
async def add_task_assignee(
    task_id: int,
    data: AddAssigneeRequest,
    session: DbSession,
    current_user: CurrentUser,
):
    service = TaskService(session)
    await service.add_assignee(task_id, data.user_id, current_user)
    return {"message": "Assignee added"}


@router.delete("/{task_id}/assignees/{user_id}", status_code=204)
async def remove_task_assignee(
    task_id: int,
    user_id: int,
    session: DbSession,
    current_user: CurrentUser,
):
    service = TaskService(session)
    await service.remove_assignee(task_id, user_id, current_user)


@router.post("/{task_id}/dependencies", status_code=201)
async def add_task_dependency(
    task_id: int,
    data: AddDependencyRequest,
    session: DbSession,
    current_user: CurrentUser,
):
    service = TaskService(session)
    await service.add_dependency(task_id, data.depends_on_task_id, current_user)
    return {"message": "Dependency added"}


@router.delete("/{task_id}/dependencies/{depends_on_id}", status_code=204)
async def remove_task_dependency(
    task_id: int,
    depends_on_id: int,
    session: DbSession,
    current_user: CurrentUser,
):
    service = TaskService(session)
    await service.remove_dependency(task_id, depends_on_id, current_user)
