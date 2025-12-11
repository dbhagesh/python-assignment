from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, BadRequestError, ForbiddenError
from app.models import Task, User, TaskAssignee, TaskDependency
from app.models.enums import UserRole, TaskStatus
from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository
from app.schemas.task import TaskCreate, TaskUpdate, BulkTaskUpdate
from app.schemas.filters import TaskFilter


class TaskService:
    def __init__(self, session: AsyncSession):
        self.repo = TaskRepository(session)
        self.user_repo = UserRepository(session)
        self.session = session

    async def get(self, id: int) -> Task:
        task = await self.repo.get_with_details(id)
        if not task:
            raise NotFoundError("Task not found")
        return task

    async def get_all(
        self, skip: int = 0, limit: int = 100, filters: TaskFilter | None = None
    ) -> list[Task]:
        if filters:
            return await self.repo.get_filtered(filters, skip, limit)
        return await self.repo.get_all(skip, limit)

    async def create(self, data: TaskCreate, user_id: int) -> Task:
        if data.parent_task_id:
            parent = await self.repo.get_by_id(data.parent_task_id)
            if not parent:
                raise NotFoundError("Parent task not found")

        task_data = data.model_dump(exclude={"assignee_ids"})
        task_data["created_by"] = user_id
        task = await self.repo.create(task_data)

        if data.assignee_ids:
            for assignee_id in data.assignee_ids:
                user = await self.user_repo.get_by_id(assignee_id)
                if user:
                    await self.repo.add_assignee(task.id, assignee_id)

        return await self.get(task.id)

    async def update(self, id: int, data: TaskUpdate, current_user: User) -> Task:
        task = await self.repo.get_by_id(id)
        if not task:
            raise NotFoundError("Task not found")

        self._check_permission(task, current_user)

        if data.status == TaskStatus.DONE:
            await self._validate_dependencies_complete(id)

        updated = await self.repo.update(id, data.model_dump(exclude_unset=True))
        return await self.get(updated.id)

    async def delete(self, id: int, current_user: User) -> bool:
        task = await self.repo.get_by_id(id)
        if not task:
            raise NotFoundError("Task not found")

        self._check_permission(task, current_user)
        return await self.repo.delete(id)

    async def bulk_update(self, data: BulkTaskUpdate, current_user: User) -> list[Task]:
        update_data = {}
        if data.status:
            update_data["status"] = data.status
        if data.priority:
            update_data["priority"] = data.priority

        tasks = []
        for task_id in data.task_ids:
            task = await self.repo.get_by_id(task_id)
            if task:
                self._check_permission(task, current_user)
                if data.status == TaskStatus.DONE:
                    await self._validate_dependencies_complete(task_id)
                updated = await self.repo.update(task_id, update_data)
                if updated:
                    tasks.append(updated)

        if data.assignee_ids is not None:
            for task in tasks:
                for assignee_id in data.assignee_ids:
                    try:
                        await self.repo.add_assignee(task.id, assignee_id)
                    except Exception:
                        pass

        return tasks

    async def add_assignee(self, task_id: int, user_id: int, current_user: User) -> TaskAssignee:
        task = await self.repo.get_by_id(task_id)
        if not task:
            raise NotFoundError("Task not found")

        self._check_permission(task, current_user)

        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found")

        return await self.repo.add_assignee(task_id, user_id)

    async def remove_assignee(self, task_id: int, user_id: int, current_user: User) -> bool:
        task = await self.repo.get_by_id(task_id)
        if not task:
            raise NotFoundError("Task not found")

        self._check_permission(task, current_user)
        return await self.repo.remove_assignee(task_id, user_id)

    async def add_dependency(
        self, task_id: int, depends_on_id: int, current_user: User
    ) -> TaskDependency:
        task = await self.repo.get_by_id(task_id)
        if not task:
            raise NotFoundError("Task not found")

        self._check_permission(task, current_user)

        depends_on = await self.repo.get_by_id(depends_on_id)
        if not depends_on:
            raise NotFoundError("Dependency task not found")

        if await self.repo.has_circular_dependency(task_id, depends_on_id):
            raise BadRequestError("Circular dependency detected")

        return await self.repo.add_dependency(task_id, depends_on_id)

    async def remove_dependency(
        self, task_id: int, depends_on_id: int, current_user: User
    ) -> bool:
        task = await self.repo.get_by_id(task_id)
        if not task:
            raise NotFoundError("Task not found")

        self._check_permission(task, current_user)
        return await self.repo.remove_dependency(task_id, depends_on_id)

    def _check_permission(self, task: Task, user: User):
        if user.role == UserRole.ADMIN:
            return
        if task.created_by != user.id:
            raise ForbiddenError("You don't have permission to modify this task")

    async def _validate_dependencies_complete(self, task_id: int):
        task = await self.repo.get_with_details(task_id)
        if not task:
            return

        for dep in task.dependencies:
            dep_task = await self.repo.get_by_id(dep.depends_on_task_id)
            if dep_task and dep_task.status != TaskStatus.DONE:
                raise BadRequestError(
                    f"Cannot complete task: dependency '{dep_task.title}' is not done"
                )
