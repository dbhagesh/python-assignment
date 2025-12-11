"""
Task Management API - Complete Example Flow
This script demonstrates all API features with detailed output.

Usage:
    1. Start the server: uvicorn app.main:app --reload
    2. Run this script: python scripts/example_flow.py
"""
import httpx
import sys
import subprocess

BASE_URL = "http://localhost:8000/api/v1"

# Colors for terminal output
class Colors:
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    END = "\033[0m"


def print_header(text: str):
    print(f"\n{Colors.BLUE}{'═' * 65}{Colors.END}")
    print(f"{Colors.YELLOW}{text}{Colors.END}")
    print(f"{Colors.BLUE}{'═' * 65}{Colors.END}")


def print_step(text: str):
    print(f"\n{Colors.GREEN}► {text}{Colors.END}")


def print_response(response: httpx.Response):
    print(f"Status: {response.status_code}")
    try:
        import json
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)


def main():
    client = httpx.Client(timeout=30.0)

    # Check server health
    print_header("CHECKING SERVER STATUS")
    try:
        health = client.get(f"{BASE_URL}/../health")
        print(f"Server is healthy: {health.json()}")
    except Exception as e:
        print(f"{Colors.RED}Error: Server is not running. Start it with: uvicorn app.main:app --reload{Colors.END}")
        sys.exit(1)

    # ========================================================================
    # 1. USER REGISTRATION
    # ========================================================================
    print_header("1. USER REGISTRATION")

    print_step("Creating Admin User (via create_admin.py script)")
    result = subprocess.run(
        ["python", "scripts/create_admin.py", "admin@company.com", "admin123", "Admin User"],
        capture_output=True, text=True
    )
    print(result.stdout.strip())

    # Get admin ID by registering and checking (or we login directly)
    # Admin was created via script, so we just login to get the token
    print_step("Verifying admin user exists by logging in")
    admin_login = client.post(f"{BASE_URL}/auth/login", data={
        "username": "admin@company.com",
        "password": "admin123"
    })
    if admin_login.status_code != 200:
        print(f"{Colors.RED}Failed to login as admin. Make sure the database is fresh.{Colors.END}")
        sys.exit(1)
    print("Admin login successful!")

    # Get admin user info
    admin_token_temp = admin_login.json()["access_token"]
    admin_info = client.get(f"{BASE_URL}/users/me", headers={"Authorization": f"Bearer {admin_token_temp}"})
    admin_id = admin_info.json()["id"]
    print(f"Admin ID: {admin_id}, Role: {admin_info.json()['role']}")

    print_step("Creating Member 1: Alice")
    alice_resp = client.post(f"{BASE_URL}/auth/register", json={
        "email": "alice@company.com",
        "password": "alice123",
        "full_name": "Alice Developer"
    })
    print_response(alice_resp)
    alice_id = alice_resp.json()["id"]

    print_step("Creating Member 2: Bob")
    bob_resp = client.post(f"{BASE_URL}/auth/register", json={
        "email": "bob@company.com",
        "password": "bob123",
        "full_name": "Bob Engineer"
    })
    print_response(bob_resp)
    bob_id = bob_resp.json()["id"]

    # ========================================================================
    # 2. USER LOGIN
    # ========================================================================
    print_header("2. USER LOGIN")

    print_step("Admin Login (already done above)")
    admin_token = admin_token_temp
    print(f"Admin Token: {admin_token[:50]}...")

    print_step("Alice Login")
    alice_token = client.post(f"{BASE_URL}/auth/login", data={
        "username": "alice@company.com",
        "password": "alice123"
    }).json()["access_token"]
    print(f"Alice Token: {alice_token[:50]}...")

    print_step("Bob Login")
    bob_token = client.post(f"{BASE_URL}/auth/login", data={
        "username": "bob@company.com",
        "password": "bob123"
    }).json()["access_token"]
    print(f"Bob Token: {bob_token[:50]}...")

    # Helper for auth headers
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    alice_headers = {"Authorization": f"Bearer {alice_token}"}
    bob_headers = {"Authorization": f"Bearer {bob_token}"}

    # ========================================================================
    # 3. ADMIN OPERATIONS
    # ========================================================================
    print_header("3. ADMIN OPERATIONS")

    print_step("Admin updates Alice's name (demonstrating admin can update any user)")
    resp = client.patch(f"{BASE_URL}/users/{alice_id}", headers=admin_headers, json={"full_name": "Alice Senior Developer"})
    print_response(resp)

    print_step("Admin lists all users (Admin-only endpoint)")
    resp = client.get(f"{BASE_URL}/users", headers=admin_headers)
    print_response(resp)

    print_step("Member (Alice) tries to list users - Should get 403 Forbidden")
    resp = client.get(f"{BASE_URL}/users", headers=alice_headers)
    print_response(resp)

    # ========================================================================
    # 4. GET CURRENT USER PROFILE
    # ========================================================================
    print_header("4. GET CURRENT USER PROFILE")

    print_step("Alice gets her profile")
    resp = client.get(f"{BASE_URL}/users/me", headers=alice_headers)
    print_response(resp)

    # ========================================================================
    # 5. CREATE TASKS
    # ========================================================================
    print_header("5. CREATE TASKS")

    print_step("Alice creates Task 1: Backend API Development (High Priority)")
    task1_resp = client.post(f"{BASE_URL}/tasks", headers=alice_headers, json={
        "title": "Backend API Development",
        "description": "Develop REST APIs for the application",
        "priority": "high",
        "status": "todo",
        "tags": ["backend", "api", "python"]
    })
    print_response(task1_resp)
    task1_id = task1_resp.json()["id"]

    print_step("Alice creates Task 2: Database Design (Urgent Priority)")
    task2_resp = client.post(f"{BASE_URL}/tasks", headers=alice_headers, json={
        "title": "Database Design",
        "description": "Design database schema for the project",
        "priority": "urgent",
        "status": "todo",
        "tags": ["database", "design"]
    })
    print_response(task2_resp)
    task2_id = task2_resp.json()["id"]

    print_step("Bob creates Task 3: Frontend Development (Medium Priority)")
    task3_resp = client.post(f"{BASE_URL}/tasks", headers=bob_headers, json={
        "title": "Frontend Development",
        "description": "Build React frontend components",
        "priority": "medium",
        "status": "todo",
        "tags": ["frontend", "react"]
    })
    print_response(task3_resp)
    task3_id = task3_resp.json()["id"]

    print_step("Bob creates Task 4: Testing (Low Priority)")
    task4_resp = client.post(f"{BASE_URL}/tasks", headers=bob_headers, json={
        "title": "Write Unit Tests",
        "description": "Create comprehensive test suite",
        "priority": "low",
        "status": "todo",
        "tags": ["testing", "qa"]
    })
    print_response(task4_resp)
    task4_id = task4_resp.json()["id"]

    # ========================================================================
    # 6. CREATE SUBTASKS
    # ========================================================================
    print_header("6. CREATE SUBTASKS")

    print_step("Alice creates Subtask under Task 1: Setup FastAPI project")
    subtask1_resp = client.post(f"{BASE_URL}/tasks", headers=alice_headers, json={
        "title": "Setup FastAPI project",
        "description": "Initialize project structure",
        "priority": "high",
        "parent_task_id": task1_id
    })
    print_response(subtask1_resp)

    print_step("Alice creates another Subtask: Implement authentication")
    subtask2_resp = client.post(f"{BASE_URL}/tasks", headers=alice_headers, json={
        "title": "Implement authentication",
        "description": "Add JWT auth",
        "priority": "high",
        "parent_task_id": task1_id
    })
    print_response(subtask2_resp)

    # ========================================================================
    # 7. VIEW TASK WITH SUBTASKS
    # ========================================================================
    print_header("7. VIEW TASK WITH SUBTASKS")

    print_step("Get Task 1 details (shows subtasks)")
    resp = client.get(f"{BASE_URL}/tasks/{task1_id}", headers=alice_headers)
    print_response(resp)

    # ========================================================================
    # 8. ADD TASK DEPENDENCIES
    # ========================================================================
    print_header("8. ADD TASK DEPENDENCIES")

    print_step("Task 1 (Backend API) depends on Task 2 (Database Design)")
    resp = client.post(f"{BASE_URL}/tasks/{task1_id}/dependencies", headers=alice_headers,
                       json={"depends_on_task_id": task2_id})
    print_response(resp)

    print_step("Task 3 (Frontend) depends on Task 1 (Backend API)")
    resp = client.post(f"{BASE_URL}/tasks/{task3_id}/dependencies", headers=bob_headers,
                       json={"depends_on_task_id": task1_id})
    print_response(resp)

    print_step("View Task 1 with dependencies")
    resp = client.get(f"{BASE_URL}/tasks/{task1_id}", headers=alice_headers)
    print_response(resp)

    print_step("Try to create circular dependency (Task 2 depends on Task 1) - Should fail")
    resp = client.post(f"{BASE_URL}/tasks/{task2_id}/dependencies", headers=alice_headers,
                       json={"depends_on_task_id": task1_id})
    print_response(resp)

    # ========================================================================
    # 9. ADD ASSIGNEES
    # ========================================================================
    print_header("9. ADD ASSIGNEES")

    print_step("Alice assigns Bob to Task 1")
    resp = client.post(f"{BASE_URL}/tasks/{task1_id}/assignees", headers=alice_headers,
                       json={"user_id": bob_id})
    print_response(resp)

    print_step("Alice assigns herself to Task 1")
    resp = client.post(f"{BASE_URL}/tasks/{task1_id}/assignees", headers=alice_headers,
                       json={"user_id": alice_id})
    print_response(resp)

    print_step("View Task 1 with assignees")
    resp = client.get(f"{BASE_URL}/tasks/{task1_id}", headers=alice_headers)
    print_response(resp)

    # ========================================================================
    # 10. UPDATE TASKS
    # ========================================================================
    print_header("10. UPDATE TASKS")

    print_step("Alice updates Task 2 to 'in_progress'")
    resp = client.patch(f"{BASE_URL}/tasks/{task2_id}", headers=alice_headers,
                        json={"status": "in_progress"})
    print_response(resp)

    print_step("Alice completes Task 2")
    resp = client.patch(f"{BASE_URL}/tasks/{task2_id}", headers=alice_headers,
                        json={"status": "done"})
    print_response(resp)

    print_step("Now Task 1 can be completed (dependency Task 2 is done)")
    resp = client.patch(f"{BASE_URL}/tasks/{task1_id}", headers=alice_headers,
                        json={"status": "done"})
    print_response(resp)

    # ========================================================================
    # 11. PERMISSION CHECK
    # ========================================================================
    print_header("11. PERMISSION CHECK")

    print_step("Bob tries to update Alice's Task 2 - Should get 403 Forbidden")
    resp = client.patch(f"{BASE_URL}/tasks/{task2_id}", headers=bob_headers,
                        json={"title": "Hacked!"})
    print_response(resp)

    print_step("Admin can update any task - Admin updates Bob's Task 3")
    resp = client.patch(f"{BASE_URL}/tasks/{task3_id}", headers=admin_headers,
                        json={"status": "in_progress", "priority": "high"})
    print_response(resp)

    # ========================================================================
    # 12. BULK UPDATE
    # ========================================================================
    print_header("12. BULK UPDATE")

    print_step("Bob bulk updates his tasks (Task 3 & 4) to 'in_progress'")
    resp = client.patch(f"{BASE_URL}/tasks/bulk/update", headers=bob_headers,
                        json={"task_ids": [task3_id, task4_id], "status": "in_progress"})
    print_response(resp)

    # ========================================================================
    # 13. FILTER TASKS
    # ========================================================================
    print_header("13. FILTER TASKS")

    print_step("Filter by status: todo")
    resp = client.post(f"{BASE_URL}/tasks/filter", headers=alice_headers,
                       json={"status": ["todo"]})
    print_response(resp)

    print_step("Filter by priority: high or urgent (OR logic)")
    resp = client.post(f"{BASE_URL}/tasks/filter", headers=alice_headers,
                       json={"priority": ["high", "urgent"], "logic": "or"})
    print_response(resp)

    print_step("Filter by status AND priority (AND logic)")
    resp = client.post(f"{BASE_URL}/tasks/filter", headers=alice_headers,
                       json={"status": ["in_progress"], "priority": ["high"], "logic": "and"})
    print_response(resp)

    print_step("Filter by tags")
    resp = client.post(f"{BASE_URL}/tasks/filter", headers=alice_headers,
                       json={"tags": ["backend"]})
    print_response(resp)

    # ========================================================================
    # 14. LIST ALL TASKS
    # ========================================================================
    print_header("14. LIST ALL TASKS")

    print_step("List all tasks with pagination (limit=3)")
    resp = client.get(f"{BASE_URL}/tasks?limit=3", headers=alice_headers)
    print_response(resp)

    # ========================================================================
    # 15. REMOVE ASSIGNEE & DEPENDENCY
    # ========================================================================
    print_header("15. REMOVE ASSIGNEE & DEPENDENCY")

    print_step("Remove Bob from Task 1 assignees")
    resp = client.delete(f"{BASE_URL}/tasks/{task1_id}/assignees/{bob_id}", headers=alice_headers)
    print(f"Status: {resp.status_code} - Bob removed from Task 1")

    print_step("Remove dependency: Task 3 no longer depends on Task 1")
    resp = client.delete(f"{BASE_URL}/tasks/{task3_id}/dependencies/{task1_id}", headers=bob_headers)
    print(f"Status: {resp.status_code} - Dependency removed")

    # ========================================================================
    # 16. DELETE TASK
    # ========================================================================
    print_header("16. DELETE TASK")

    print_step("Bob deletes Task 4")
    resp = client.delete(f"{BASE_URL}/tasks/{task4_id}", headers=bob_headers)
    print(f"Status: {resp.status_code} - Task 4 deleted")

    print_step("Verify Task 4 is deleted")
    resp = client.get(f"{BASE_URL}/tasks/{task4_id}", headers=bob_headers)
    print_response(resp)

    # ========================================================================
    # SUMMARY
    # ========================================================================
    print_header("EXAMPLE FLOW COMPLETE")

    print("""
Summary of operations performed:
--------------------------------
1. Created 3 users: Admin, Alice (member), Bob (member)
2. Admin promoted to admin role
3. Admin listed all users (admin-only)
4. Created 4 tasks (2 by Alice, 2 by Bob)
5. Created 2 subtasks under Task 1
6. Added dependencies: Task 1 → Task 2, Task 3 → Task 1
7. Demonstrated circular dependency prevention
8. Added assignees to tasks
9. Updated task status and priority
10. Demonstrated permission checks (member can't edit others' tasks)
11. Admin can edit any task
12. Bulk updated multiple tasks
13. Filtered tasks by status, priority, tags with AND/OR logic
14. Listed tasks with pagination
15. Removed assignee and dependency
16. Deleted a task

All API features demonstrated successfully!
""")

    client.close()


if __name__ == "__main__":
    main()
