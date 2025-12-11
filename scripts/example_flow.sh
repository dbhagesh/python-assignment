#!/bin/bash

# Task Management API - Complete Example Flow
# This script demonstrates all API features

BASE_URL="http://localhost:8000/api/v1"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_header() {
    echo ""
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
    echo -e "${YELLOW}$1${NC}"
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
}

print_step() {
    echo ""
    echo -e "${GREEN}► $1${NC}"
}

# Check if server is running
print_header "CHECKING SERVER STATUS"
HEALTH=$(curl -s $BASE_URL/../health)
if [ -z "$HEALTH" ]; then
    echo "Error: Server is not running. Start it with: uvicorn app.main:app --reload"
    exit 1
fi
echo "Server is healthy: $HEALTH"

# ============================================================================
# 1. USER REGISTRATION
# ============================================================================
print_header "1. USER REGISTRATION"

print_step "Creating Admin User"
ADMIN_RESPONSE=$(curl -s -X POST "$BASE_URL/auth/register" \
    -H "Content-Type: application/json" \
    -d '{"email": "admin@company.com", "password": "admin123", "full_name": "Admin User"}')
echo "$ADMIN_RESPONSE" | python3 -m json.tool
ADMIN_ID=$(echo "$ADMIN_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

print_step "Creating Member 1: Alice"
ALICE_RESPONSE=$(curl -s -X POST "$BASE_URL/auth/register" \
    -H "Content-Type: application/json" \
    -d '{"email": "alice@company.com", "password": "alice123", "full_name": "Alice Developer"}')
echo "$ALICE_RESPONSE" | python3 -m json.tool
ALICE_ID=$(echo "$ALICE_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

print_step "Creating Member 2: Bob"
BOB_RESPONSE=$(curl -s -X POST "$BASE_URL/auth/register" \
    -H "Content-Type: application/json" \
    -d '{"email": "bob@company.com", "password": "bob123", "full_name": "Bob Engineer"}')
echo "$BOB_RESPONSE" | python3 -m json.tool
BOB_ID=$(echo "$BOB_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

# ============================================================================
# 2. USER LOGIN
# ============================================================================
print_header "2. USER LOGIN"

print_step "Admin Login"
ADMIN_TOKEN=$(curl -s -X POST "$BASE_URL/auth/login" \
    -d "username=admin@company.com&password=admin123" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")
echo "Admin Token: ${ADMIN_TOKEN:0:50}..."

print_step "Alice Login"
ALICE_TOKEN=$(curl -s -X POST "$BASE_URL/auth/login" \
    -d "username=alice@company.com&password=alice123" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")
echo "Alice Token: ${ALICE_TOKEN:0:50}..."

print_step "Bob Login"
BOB_TOKEN=$(curl -s -X POST "$BASE_URL/auth/login" \
    -d "username=bob@company.com&password=bob123" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")
echo "Bob Token: ${BOB_TOKEN:0:50}..."

# ============================================================================
# 3. ADMIN: PROMOTE USER TO ADMIN & LIST USERS
# ============================================================================
print_header "3. ADMIN OPERATIONS"

print_step "Admin promotes themselves to admin role"
curl -s -X PATCH "$BASE_URL/users/$ADMIN_ID" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"role": "admin"}' | python3 -m json.tool

print_step "Admin lists all users (Admin-only endpoint)"
curl -s "$BASE_URL/users" \
    -H "Authorization: Bearer $ADMIN_TOKEN" | python3 -m json.tool

print_step "Member (Alice) tries to list users - Should get 403 Forbidden"
curl -s "$BASE_URL/users" \
    -H "Authorization: Bearer $ALICE_TOKEN" | python3 -m json.tool

# ============================================================================
# 4. GET CURRENT USER PROFILE
# ============================================================================
print_header "4. GET CURRENT USER PROFILE"

print_step "Alice gets her profile"
curl -s "$BASE_URL/users/me" \
    -H "Authorization: Bearer $ALICE_TOKEN" | python3 -m json.tool

# ============================================================================
# 5. CREATE TASKS
# ============================================================================
print_header "5. CREATE TASKS"

print_step "Alice creates Task 1: Backend API Development (High Priority)"
TASK1_RESPONSE=$(curl -s -X POST "$BASE_URL/tasks" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "title": "Backend API Development",
        "description": "Develop REST APIs for the application",
        "priority": "high",
        "status": "todo",
        "tags": ["backend", "api", "python"]
    }')
echo "$TASK1_RESPONSE" | python3 -m json.tool
TASK1_ID=$(echo "$TASK1_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

print_step "Alice creates Task 2: Database Design (Urgent Priority)"
TASK2_RESPONSE=$(curl -s -X POST "$BASE_URL/tasks" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "title": "Database Design",
        "description": "Design database schema for the project",
        "priority": "urgent",
        "status": "todo",
        "tags": ["database", "design"]
    }')
echo "$TASK2_RESPONSE" | python3 -m json.tool
TASK2_ID=$(echo "$TASK2_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

print_step "Bob creates Task 3: Frontend Development (Medium Priority)"
TASK3_RESPONSE=$(curl -s -X POST "$BASE_URL/tasks" \
    -H "Authorization: Bearer $BOB_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "title": "Frontend Development",
        "description": "Build React frontend components",
        "priority": "medium",
        "status": "todo",
        "tags": ["frontend", "react"]
    }')
echo "$TASK3_RESPONSE" | python3 -m json.tool
TASK3_ID=$(echo "$TASK3_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

print_step "Bob creates Task 4: Testing (Low Priority)"
TASK4_RESPONSE=$(curl -s -X POST "$BASE_URL/tasks" \
    -H "Authorization: Bearer $BOB_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "title": "Write Unit Tests",
        "description": "Create comprehensive test suite",
        "priority": "low",
        "status": "todo",
        "tags": ["testing", "qa"]
    }')
echo "$TASK4_RESPONSE" | python3 -m json.tool
TASK4_ID=$(echo "$TASK4_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

# ============================================================================
# 6. CREATE SUBTASKS
# ============================================================================
print_header "6. CREATE SUBTASKS"

print_step "Alice creates Subtask under Task 1: Setup FastAPI project"
SUBTASK1_RESPONSE=$(curl -s -X POST "$BASE_URL/tasks" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{
        \"title\": \"Setup FastAPI project\",
        \"description\": \"Initialize project structure\",
        \"priority\": \"high\",
        \"parent_task_id\": $TASK1_ID
    }")
echo "$SUBTASK1_RESPONSE" | python3 -m json.tool
SUBTASK1_ID=$(echo "$SUBTASK1_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

print_step "Alice creates another Subtask: Implement authentication"
SUBTASK2_RESPONSE=$(curl -s -X POST "$BASE_URL/tasks" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{
        \"title\": \"Implement authentication\",
        \"description\": \"Add JWT auth\",
        \"priority\": \"high\",
        \"parent_task_id\": $TASK1_ID
    }")
echo "$SUBTASK2_RESPONSE" | python3 -m json.tool
SUBTASK2_ID=$(echo "$SUBTASK2_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

# ============================================================================
# 7. VIEW TASK WITH SUBTASKS
# ============================================================================
print_header "7. VIEW TASK WITH SUBTASKS"

print_step "Get Task 1 details (shows subtasks)"
curl -s "$BASE_URL/tasks/$TASK1_ID" \
    -H "Authorization: Bearer $ALICE_TOKEN" | python3 -m json.tool

# ============================================================================
# 8. ADD TASK DEPENDENCIES
# ============================================================================
print_header "8. ADD TASK DEPENDENCIES"

print_step "Task 1 (Backend API) depends on Task 2 (Database Design)"
curl -s -X POST "$BASE_URL/tasks/$TASK1_ID/dependencies" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"depends_on_task_id\": $TASK2_ID}" | python3 -m json.tool

print_step "Task 3 (Frontend) depends on Task 1 (Backend API)"
curl -s -X POST "$BASE_URL/tasks/$TASK3_ID/dependencies" \
    -H "Authorization: Bearer $BOB_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"depends_on_task_id\": $TASK1_ID}" | python3 -m json.tool

print_step "View Task 1 with dependencies"
curl -s "$BASE_URL/tasks/$TASK1_ID" \
    -H "Authorization: Bearer $ALICE_TOKEN" | python3 -m json.tool

print_step "Try to create circular dependency (Task 2 depends on Task 1) - Should fail"
curl -s -X POST "$BASE_URL/tasks/$TASK2_ID/dependencies" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"depends_on_task_id\": $TASK1_ID}" | python3 -m json.tool

# ============================================================================
# 9. ADD ASSIGNEES
# ============================================================================
print_header "9. ADD ASSIGNEES"

print_step "Alice assigns Bob to Task 1"
curl -s -X POST "$BASE_URL/tasks/$TASK1_ID/assignees" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"user_id\": $BOB_ID}" | python3 -m json.tool

print_step "Alice assigns herself to Task 1"
curl -s -X POST "$BASE_URL/tasks/$TASK1_ID/assignees" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"user_id\": $ALICE_ID}" | python3 -m json.tool

print_step "View Task 1 with assignees"
curl -s "$BASE_URL/tasks/$TASK1_ID" \
    -H "Authorization: Bearer $ALICE_TOKEN" | python3 -m json.tool

# ============================================================================
# 10. UPDATE TASKS
# ============================================================================
print_header "10. UPDATE TASKS"

print_step "Alice updates Task 2 to 'in_progress'"
curl -s -X PATCH "$BASE_URL/tasks/$TASK2_ID" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"status": "in_progress"}' | python3 -m json.tool

print_step "Alice completes Task 2"
curl -s -X PATCH "$BASE_URL/tasks/$TASK2_ID" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"status": "done"}' | python3 -m json.tool

print_step "Try to complete Task 1 before dependencies are done - Should fail"
echo "(Task 1 depends on Task 2, but Task 2 is already done, so this should work)"
curl -s -X PATCH "$BASE_URL/tasks/$TASK1_ID" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"status": "done"}' | python3 -m json.tool

# ============================================================================
# 11. PERMISSION CHECK - MEMBER CAN'T EDIT OTHERS' TASKS
# ============================================================================
print_header "11. PERMISSION CHECK"

print_step "Bob tries to update Alice's Task 2 - Should get 403 Forbidden"
curl -s -X PATCH "$BASE_URL/tasks/$TASK2_ID" \
    -H "Authorization: Bearer $BOB_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"title": "Hacked!"}' | python3 -m json.tool

print_step "Admin can update any task - Admin updates Bob's Task 3"
curl -s -X PATCH "$BASE_URL/tasks/$TASK3_ID" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"status": "in_progress", "priority": "high"}' | python3 -m json.tool

# ============================================================================
# 12. BULK UPDATE
# ============================================================================
print_header "12. BULK UPDATE"

print_step "Bob bulk updates his tasks (Task 3 & 4) to 'in_progress'"
curl -s -X PATCH "$BASE_URL/tasks/bulk/update" \
    -H "Authorization: Bearer $BOB_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"task_ids\": [$TASK3_ID, $TASK4_ID], \"status\": \"in_progress\"}" | python3 -m json.tool

# ============================================================================
# 13. FILTER TASKS
# ============================================================================
print_header "13. FILTER TASKS"

print_step "Filter by status: todo"
curl -s -X POST "$BASE_URL/tasks/filter" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"status": ["todo"]}' | python3 -m json.tool

print_step "Filter by priority: high or urgent (OR logic)"
curl -s -X POST "$BASE_URL/tasks/filter" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"priority": ["high", "urgent"], "logic": "or"}' | python3 -m json.tool

print_step "Filter by status AND priority (AND logic)"
curl -s -X POST "$BASE_URL/tasks/filter" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"status": ["in_progress"], "priority": ["high"], "logic": "and"}' | python3 -m json.tool

print_step "Filter by tags"
curl -s -X POST "$BASE_URL/tasks/filter" \
    -H "Authorization: Bearer $ALICE_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"tags": ["backend"]}' | python3 -m json.tool

# ============================================================================
# 14. LIST ALL TASKS
# ============================================================================
print_header "14. LIST ALL TASKS"

print_step "List all tasks with pagination (limit=3)"
curl -s "$BASE_URL/tasks?limit=3" \
    -H "Authorization: Bearer $ALICE_TOKEN" | python3 -m json.tool

# ============================================================================
# 15. REMOVE ASSIGNEE & DEPENDENCY
# ============================================================================
print_header "15. REMOVE ASSIGNEE & DEPENDENCY"

print_step "Remove Bob from Task 1 assignees"
curl -s -X DELETE "$BASE_URL/tasks/$TASK1_ID/assignees/$BOB_ID" \
    -H "Authorization: Bearer $ALICE_TOKEN"
echo "Removed Bob from Task 1"

print_step "Remove dependency: Task 3 no longer depends on Task 1"
curl -s -X DELETE "$BASE_URL/tasks/$TASK3_ID/dependencies/$TASK1_ID" \
    -H "Authorization: Bearer $BOB_TOKEN"
echo "Removed dependency"

# ============================================================================
# 16. DELETE TASK
# ============================================================================
print_header "16. DELETE TASK"

print_step "Bob deletes Task 4"
curl -s -X DELETE "$BASE_URL/tasks/$TASK4_ID" \
    -H "Authorization: Bearer $BOB_TOKEN"
echo "Task 4 deleted"

print_step "Verify Task 4 is deleted"
curl -s "$BASE_URL/tasks/$TASK4_ID" \
    -H "Authorization: Bearer $BOB_TOKEN" | python3 -m json.tool

# ============================================================================
# SUMMARY
# ============================================================================
print_header "EXAMPLE FLOW COMPLETE"

echo "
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
"
