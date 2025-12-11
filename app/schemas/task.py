from datetime import datetime

from pydantic import BaseModel

from app.models.enums import TaskStatus, TaskPriority
from app.schemas.user import UserResponse


class TaskAssigneeResponse(BaseModel):
    user_id: int
    assigned_at: datetime
    user: UserResponse | None = None

    model_config = {"from_attributes": True}


class TaskDependencyResponse(BaseModel):
    depends_on_task_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class TaskBase(BaseModel):
    title: str
    description: str | None = None
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: datetime | None = None
    tags: list[str] | None = None


class TaskCreate(TaskBase):
    parent_task_id: int | None = None
    assignee_ids: list[int] | None = None


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    due_date: datetime | None = None
    tags: list[str] | None = None


class TaskResponse(TaskBase):
    id: int
    parent_task_id: int | None
    created_by: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TaskDetailResponse(TaskResponse):
    subtasks: list["TaskResponse"] = []
    assignees: list[TaskAssigneeResponse] = []
    dependencies: list[TaskDependencyResponse] = []


class BulkTaskUpdate(BaseModel):
    task_ids: list[int]
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    assignee_ids: list[int] | None = None


class AddDependencyRequest(BaseModel):
    depends_on_task_id: int


class AddAssigneeRequest(BaseModel):
    user_id: int
