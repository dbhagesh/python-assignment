from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Task, TaskAssignee, TaskDependency
from app.models.enums import TaskStatus, TaskPriority
from app.repositories.base import BaseRepository
from app.schemas.filters import TaskFilter, FilterLogic


class TaskRepository(BaseRepository[Task]):
    def __init__(self, session: AsyncSession):
        super().__init__(session, Task)

    async def get_with_details(self, id: int) -> Task | None:
        result = await self.session.execute(
            select(Task)
            .options(
                selectinload(Task.subtasks),
                selectinload(Task.assignees).selectinload(TaskAssignee.user),
                selectinload(Task.dependencies),
            )
            .where(Task.id == id)
        )
        return result.scalar_one_or_none()

    async def get_filtered(
        self, filters: TaskFilter, skip: int = 0, limit: int = 100
    ) -> list[Task]:
        query = select(Task)
        conditions = []

        if filters.status:
            conditions.append(Task.status.in_(filters.status))

        if filters.priority:
            conditions.append(Task.priority.in_(filters.priority))

        if filters.due_date_from:
            conditions.append(Task.due_date >= filters.due_date_from)

        if filters.due_date_to:
            conditions.append(Task.due_date <= filters.due_date_to)

        if filters.tags:
            for tag in filters.tags:
                conditions.append(Task.tags.contains([tag]))

        if filters.assignee_ids:
            subquery = select(TaskAssignee.task_id).where(
                TaskAssignee.user_id.in_(filters.assignee_ids)
            )
            conditions.append(Task.id.in_(subquery))

        if conditions:
            if filters.logic == FilterLogic.AND:
                query = query.where(and_(*conditions))
            else:
                query = query.where(or_(*conditions))

        result = await self.session.execute(query.offset(skip).limit(limit))
        return list(result.scalars().all())

    async def bulk_update(
        self, task_ids: list[int], update_data: dict
    ) -> list[Task]:
        tasks = []
        for task_id in task_ids:
            task = await self.update(task_id, update_data)
            if task:
                tasks.append(task)
        return tasks

    async def add_assignee(self, task_id: int, user_id: int) -> TaskAssignee:
        assignee = TaskAssignee(task_id=task_id, user_id=user_id)
        self.session.add(assignee)
        await self.session.commit()
        await self.session.refresh(assignee)
        return assignee

    async def remove_assignee(self, task_id: int, user_id: int) -> bool:
        result = await self.session.execute(
            select(TaskAssignee).where(
                TaskAssignee.task_id == task_id,
                TaskAssignee.user_id == user_id
            )
        )
        assignee = result.scalar_one_or_none()
        if not assignee:
            return False
        await self.session.delete(assignee)
        await self.session.commit()
        return True

    async def add_dependency(self, task_id: int, depends_on_id: int) -> TaskDependency:
        dependency = TaskDependency(task_id=task_id, depends_on_task_id=depends_on_id)
        self.session.add(dependency)
        await self.session.commit()
        await self.session.refresh(dependency)
        return dependency

    async def remove_dependency(self, task_id: int, depends_on_id: int) -> bool:
        result = await self.session.execute(
            select(TaskDependency).where(
                TaskDependency.task_id == task_id,
                TaskDependency.depends_on_task_id == depends_on_id
            )
        )
        dependency = result.scalar_one_or_none()
        if not dependency:
            return False
        await self.session.delete(dependency)
        await self.session.commit()
        return True

    async def get_all_dependencies(self, task_id: int) -> set[int]:
        visited = set()
        to_visit = [task_id]

        while to_visit:
            current = to_visit.pop()
            if current in visited:
                continue
            visited.add(current)

            result = await self.session.execute(
                select(TaskDependency.depends_on_task_id).where(
                    TaskDependency.task_id == current
                )
            )
            for (dep_id,) in result:
                if dep_id not in visited:
                    to_visit.append(dep_id)

        visited.discard(task_id)
        return visited

    async def has_circular_dependency(self, task_id: int, depends_on_id: int) -> bool:
        if task_id == depends_on_id:
            return True
        all_deps = await self.get_all_dependencies(depends_on_id)
        return task_id in all_deps
