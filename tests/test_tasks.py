import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Task
from app.models.enums import TaskStatus, TaskPriority


class TestTaskCRUD:
    async def test_create_task(self, client: AsyncClient, auth_headers):
        response = await client.post(
            "/api/v1/tasks",
            headers=auth_headers,
            json={
                "title": "Test Task",
                "description": "Test Description",
                "priority": "high",
                "tags": ["backend", "api"],
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Task"
        assert data["description"] == "Test Description"
        assert data["priority"] == "high"
        assert data["status"] == "todo"
        assert data["tags"] == ["backend", "api"]

    async def test_create_task_minimal(self, client: AsyncClient, auth_headers):
        response = await client.post(
            "/api/v1/tasks",
            headers=auth_headers,
            json={"title": "Minimal Task"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Minimal Task"
        assert data["status"] == "todo"
        assert data["priority"] == "medium"

    async def test_create_subtask(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        parent = Task(title="Parent Task", created_by=test_user.id)
        db_session.add(parent)
        await db_session.commit()
        await db_session.refresh(parent)

        response = await client.post(
            "/api/v1/tasks",
            headers=auth_headers,
            json={"title": "Subtask", "parent_task_id": parent.id},
        )
        assert response.status_code == 201
        assert response.json()["parent_task_id"] == parent.id

    async def test_create_subtask_invalid_parent(self, client: AsyncClient, auth_headers):
        response = await client.post(
            "/api/v1/tasks",
            headers=auth_headers,
            json={"title": "Subtask", "parent_task_id": 9999},
        )
        assert response.status_code == 404

    async def test_create_task_no_auth(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/tasks",
            json={"title": "Test Task"},
        )
        assert response.status_code == 401

    async def test_list_tasks(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        for i in range(3):
            db_session.add(Task(title=f"Task {i}", created_by=test_user.id))
        await db_session.commit()

        response = await client.get("/api/v1/tasks", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3

    async def test_list_tasks_pagination(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        for i in range(5):
            db_session.add(Task(title=f"Task {i}", created_by=test_user.id))
        await db_session.commit()

        response = await client.get("/api/v1/tasks?skip=0&limit=2", headers=auth_headers)
        assert response.status_code == 200
        assert len(response.json()) == 2

    async def test_get_task(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        task = Task(title="Get Me", description="Task to get", created_by=test_user.id)
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await client.get(f"/api/v1/tasks/{task.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Get Me"
        assert "subtasks" in data
        assert "assignees" in data
        assert "dependencies" in data

    async def test_get_task_not_found(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/v1/tasks/9999", headers=auth_headers)
        assert response.status_code == 404

    async def test_update_task(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        task = Task(title="Original", created_by=test_user.id)
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await client.patch(
            f"/api/v1/tasks/{task.id}",
            headers=auth_headers,
            json={"title": "Updated", "status": "in_progress"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated"
        assert data["status"] == "in_progress"

    async def test_update_task_not_owner(self, client: AsyncClient, auth_headers, db_session: AsyncSession, admin_user):
        task = Task(title="Admin Task", created_by=admin_user.id)
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await client.patch(
            f"/api/v1/tasks/{task.id}",
            headers=auth_headers,
            json={"title": "Hacked"},
        )
        assert response.status_code == 403

    async def test_update_task_as_admin(self, client: AsyncClient, admin_headers, db_session: AsyncSession, test_user):
        task = Task(title="User Task", created_by=test_user.id)
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await client.patch(
            f"/api/v1/tasks/{task.id}",
            headers=admin_headers,
            json={"title": "Admin Updated"},
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Admin Updated"

    async def test_delete_task(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        task = Task(title="Delete Me", created_by=test_user.id)
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await client.delete(f"/api/v1/tasks/{task.id}", headers=auth_headers)
        assert response.status_code == 204

        response = await client.get(f"/api/v1/tasks/{task.id}", headers=auth_headers)
        assert response.status_code == 404

    async def test_delete_task_not_owner(self, client: AsyncClient, auth_headers, db_session: AsyncSession, admin_user):
        task = Task(title="Admin Task", created_by=admin_user.id)
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await client.delete(f"/api/v1/tasks/{task.id}", headers=auth_headers)
        assert response.status_code == 403


class TestBulkOperations:
    async def test_bulk_update_status(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        tasks = []
        for i in range(3):
            task = Task(title=f"Bulk Task {i}", created_by=test_user.id)
            db_session.add(task)
            tasks.append(task)
        await db_session.commit()
        for task in tasks:
            await db_session.refresh(task)

        task_ids = [t.id for t in tasks]
        response = await client.patch(
            "/api/v1/tasks/bulk/update",
            headers=auth_headers,
            json={"task_ids": task_ids, "status": "in_progress"},
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        for task in data:
            assert task["status"] == "in_progress"

    async def test_bulk_update_priority(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        tasks = []
        for i in range(2):
            task = Task(title=f"Priority Task {i}", created_by=test_user.id)
            db_session.add(task)
            tasks.append(task)
        await db_session.commit()
        for task in tasks:
            await db_session.refresh(task)

        response = await client.patch(
            "/api/v1/tasks/bulk/update",
            headers=auth_headers,
            json={"task_ids": [t.id for t in tasks], "priority": "urgent"},
        )
        assert response.status_code == 200
        for task in response.json():
            assert task["priority"] == "urgent"

    async def test_bulk_update_permission_denied(self, client: AsyncClient, auth_headers, db_session: AsyncSession, admin_user):
        task = Task(title="Admin Task", created_by=admin_user.id)
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await client.patch(
            "/api/v1/tasks/bulk/update",
            headers=auth_headers,
            json={"task_ids": [task.id], "status": "done"},
        )
        assert response.status_code == 403


class TestTaskFilters:
    async def test_filter_by_status(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        db_session.add(Task(title="Todo Task", status=TaskStatus.TODO, created_by=test_user.id))
        db_session.add(Task(title="Done Task", status=TaskStatus.DONE, created_by=test_user.id))
        await db_session.commit()

        response = await client.post(
            "/api/v1/tasks/filter",
            headers=auth_headers,
            json={"status": ["todo"]},
        )
        assert response.status_code == 200
        data = response.json()
        assert all(t["status"] == "todo" for t in data)

    async def test_filter_by_priority(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        db_session.add(Task(title="High Task", priority=TaskPriority.HIGH, created_by=test_user.id))
        db_session.add(Task(title="Low Task", priority=TaskPriority.LOW, created_by=test_user.id))
        await db_session.commit()

        response = await client.post(
            "/api/v1/tasks/filter",
            headers=auth_headers,
            json={"priority": ["high", "urgent"]},
        )
        assert response.status_code == 200
        data = response.json()
        assert all(t["priority"] in ["high", "urgent"] for t in data)

    async def test_filter_by_multiple_criteria_and(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        db_session.add(Task(title="Match", status=TaskStatus.TODO, priority=TaskPriority.HIGH, created_by=test_user.id))
        db_session.add(Task(title="No Match", status=TaskStatus.DONE, priority=TaskPriority.HIGH, created_by=test_user.id))
        await db_session.commit()

        response = await client.post(
            "/api/v1/tasks/filter",
            headers=auth_headers,
            json={"status": ["todo"], "priority": ["high"], "logic": "and"},
        )
        assert response.status_code == 200
        data = response.json()
        for task in data:
            assert task["status"] == "todo"
            assert task["priority"] == "high"

    async def test_filter_by_multiple_criteria_or(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        db_session.add(Task(title="Todo Low", status=TaskStatus.TODO, priority=TaskPriority.LOW, created_by=test_user.id))
        db_session.add(Task(title="Done High", status=TaskStatus.DONE, priority=TaskPriority.HIGH, created_by=test_user.id))
        await db_session.commit()

        response = await client.post(
            "/api/v1/tasks/filter",
            headers=auth_headers,
            json={"status": ["todo"], "priority": ["high"], "logic": "or"},
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2


class TestTaskAssignees:
    async def test_add_assignee(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user, admin_user):
        task = Task(title="Assignee Task", created_by=test_user.id)
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await client.post(
            f"/api/v1/tasks/{task.id}/assignees",
            headers=auth_headers,
            json={"user_id": admin_user.id},
        )
        assert response.status_code == 201

        task_response = await client.get(f"/api/v1/tasks/{task.id}", headers=auth_headers)
        assignees = task_response.json()["assignees"]
        assert any(a["user_id"] == admin_user.id for a in assignees)

    async def test_add_assignee_invalid_user(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        task = Task(title="Task", created_by=test_user.id)
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await client.post(
            f"/api/v1/tasks/{task.id}/assignees",
            headers=auth_headers,
            json={"user_id": 9999},
        )
        assert response.status_code == 404

    async def test_remove_assignee(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user, admin_user):
        task = Task(title="Task", created_by=test_user.id)
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        await client.post(
            f"/api/v1/tasks/{task.id}/assignees",
            headers=auth_headers,
            json={"user_id": admin_user.id},
        )

        response = await client.delete(
            f"/api/v1/tasks/{task.id}/assignees/{admin_user.id}",
            headers=auth_headers,
        )
        assert response.status_code == 204


class TestTaskDependencies:
    async def test_add_dependency(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        task1 = Task(title="Task 1", created_by=test_user.id)
        task2 = Task(title="Task 2", created_by=test_user.id)
        db_session.add_all([task1, task2])
        await db_session.commit()
        await db_session.refresh(task1)
        await db_session.refresh(task2)

        response = await client.post(
            f"/api/v1/tasks/{task2.id}/dependencies",
            headers=auth_headers,
            json={"depends_on_task_id": task1.id},
        )
        assert response.status_code == 201

        task_response = await client.get(f"/api/v1/tasks/{task2.id}", headers=auth_headers)
        deps = task_response.json()["dependencies"]
        assert any(d["depends_on_task_id"] == task1.id for d in deps)

    async def test_add_dependency_circular_detection(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        task1 = Task(title="Task 1", created_by=test_user.id)
        task2 = Task(title="Task 2", created_by=test_user.id)
        db_session.add_all([task1, task2])
        await db_session.commit()
        await db_session.refresh(task1)
        await db_session.refresh(task2)

        await client.post(
            f"/api/v1/tasks/{task2.id}/dependencies",
            headers=auth_headers,
            json={"depends_on_task_id": task1.id},
        )

        response = await client.post(
            f"/api/v1/tasks/{task1.id}/dependencies",
            headers=auth_headers,
            json={"depends_on_task_id": task2.id},
        )
        assert response.status_code == 400
        assert "Circular" in response.json()["detail"]

    async def test_add_self_dependency(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        task = Task(title="Task", created_by=test_user.id)
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await client.post(
            f"/api/v1/tasks/{task.id}/dependencies",
            headers=auth_headers,
            json={"depends_on_task_id": task.id},
        )
        assert response.status_code == 400

    async def test_complete_task_with_incomplete_dependency(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        task1 = Task(title="Blocker", status=TaskStatus.TODO, created_by=test_user.id)
        task2 = Task(title="Blocked", created_by=test_user.id)
        db_session.add_all([task1, task2])
        await db_session.commit()
        await db_session.refresh(task1)
        await db_session.refresh(task2)

        await client.post(
            f"/api/v1/tasks/{task2.id}/dependencies",
            headers=auth_headers,
            json={"depends_on_task_id": task1.id},
        )

        response = await client.patch(
            f"/api/v1/tasks/{task2.id}",
            headers=auth_headers,
            json={"status": "done"},
        )
        assert response.status_code == 400
        assert "dependency" in response.json()["detail"].lower()

    async def test_complete_task_with_completed_dependency(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        task1 = Task(title="Blocker", status=TaskStatus.DONE, created_by=test_user.id)
        task2 = Task(title="Blocked", created_by=test_user.id)
        db_session.add_all([task1, task2])
        await db_session.commit()
        await db_session.refresh(task1)
        await db_session.refresh(task2)

        await client.post(
            f"/api/v1/tasks/{task2.id}/dependencies",
            headers=auth_headers,
            json={"depends_on_task_id": task1.id},
        )

        response = await client.patch(
            f"/api/v1/tasks/{task2.id}",
            headers=auth_headers,
            json={"status": "done"},
        )
        assert response.status_code == 200

    async def test_remove_dependency(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        task1 = Task(title="Task 1", created_by=test_user.id)
        task2 = Task(title="Task 2", created_by=test_user.id)
        db_session.add_all([task1, task2])
        await db_session.commit()
        await db_session.refresh(task1)
        await db_session.refresh(task2)

        await client.post(
            f"/api/v1/tasks/{task2.id}/dependencies",
            headers=auth_headers,
            json={"depends_on_task_id": task1.id},
        )

        response = await client.delete(
            f"/api/v1/tasks/{task2.id}/dependencies/{task1.id}",
            headers=auth_headers,
        )
        assert response.status_code == 204

    async def test_add_dependency_invalid_task(self, client: AsyncClient, auth_headers, db_session: AsyncSession, test_user):
        task = Task(title="Task", created_by=test_user.id)
        db_session.add(task)
        await db_session.commit()
        await db_session.refresh(task)

        response = await client.post(
            f"/api/v1/tasks/{task.id}/dependencies",
            headers=auth_headers,
            json={"depends_on_task_id": 9999},
        )
        assert response.status_code == 404
