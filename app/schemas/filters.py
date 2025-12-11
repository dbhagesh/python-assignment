from datetime import datetime
from enum import Enum

from pydantic import BaseModel

from app.models.enums import TaskStatus, TaskPriority


class FilterLogic(str, Enum):
    AND = "and"
    OR = "or"


class TaskFilter(BaseModel):
    status: list[TaskStatus] | None = None
    priority: list[TaskPriority] | None = None
    assignee_ids: list[int] | None = None
    tags: list[str] | None = None
    due_date_from: datetime | None = None
    due_date_to: datetime | None = None
    logic: FilterLogic = FilterLogic.AND
