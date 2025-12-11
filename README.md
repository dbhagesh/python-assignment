# Task Management API

A RESTful API for task management built with FastAPI, featuring role-based access control, task dependencies, and advanced filtering.

## Features Implemented

### Core Requirements
- Task CRUD operations with subtasks support
- JWT-based authentication with role-based access control (Admin/Member)
- SQLite database with async SQLAlchemy ORM
- Indexed queries for fast response times
- Bulk task updates

### Product Features (2 of 4 Selected)

**1. Advanced Filtering (AND/OR logic)**

Chose this feature because filtering is fundamental to any task management system. Users need to quickly find tasks by status, priority, assignees, due dates, or tags. The AND/OR logic provides flexibility for complex queries.

**2. Task Dependencies**

Chose this feature because it's essential for project management workflows. Tasks often have prerequisites, and preventing completion until dependencies are met ensures proper task sequencing. Implemented circular dependency detection to maintain data integrity.

## Tech Stack

- Python 3.11+
- FastAPI
- SQLAlchemy (async)
- SQLite (aiosqlite)
- Pydantic v2
- JWT (python-jose)

## Project Structure

```
app/
├── api/v1/          # Route handlers
├── core/            # Interfaces, exceptions, security
├── models/          # SQLAlchemy ORM models
├── repositories/    # Data access layer
├── schemas/         # Pydantic DTOs
└── services/        # Business logic
```

## Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create an admin user (optional, for first-time setup)
python scripts/create_admin.py admin@example.com yourpassword "Admin User"

# Run the server
uvicorn app.main:app --reload
```

API docs available at: http://localhost:8000/docs

### Creating an Admin User

New users registered via `/api/v1/auth/register` are assigned the **Member** role by default. To create an admin user:

```bash
python scripts/create_admin.py <email> <password> "<full_name>"
```

Example:
```bash
python scripts/create_admin.py admin@example.com secret123 "Admin User"
```

Once created, login with the admin credentials to access admin-only endpoints.

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login (returns JWT) |

### Users
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/users/me` | Current user profile |
| GET | `/api/v1/users` | List all users (admin) |
| GET | `/api/v1/users/{id}` | Get user by ID |
| PATCH | `/api/v1/users/{id}` | Update user (admin) |

### Tasks
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/tasks` | List tasks |
| POST | `/api/v1/tasks` | Create task |
| GET | `/api/v1/tasks/{id}` | Get task details |
| PATCH | `/api/v1/tasks/{id}` | Update task |
| DELETE | `/api/v1/tasks/{id}` | Delete task |
| POST | `/api/v1/tasks/filter` | Filter tasks (AND/OR) |
| PATCH | `/api/v1/tasks/bulk/update` | Bulk update tasks |

### Assignees
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/tasks/{id}/assignees` | Add assignee |
| DELETE | `/api/v1/tasks/{id}/assignees/{user_id}` | Remove assignee |

### Dependencies
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/tasks/{id}/dependencies` | Add dependency |
| DELETE | `/api/v1/tasks/{id}/dependencies/{dep_id}` | Remove dependency |

## Role-Based Access Control (RBAC)

The API implements two roles: **Admin** and **Member**. New users are assigned the Member role by default.

### Permission Matrix

| Action | Admin | Member |
|--------|:-----:|:------:|
| **Users** | | |
| View own profile | Yes | Yes |
| List all users | Yes | No |
| Get user by ID | Yes | Yes |
| Update any user | Yes | No |
| **Tasks** | | |
| Create task | Yes | Yes |
| List/filter tasks | Yes | Yes |
| View any task | Yes | Yes |
| Update own task | Yes | Yes |
| Update others' task | Yes | No |
| Delete own task | Yes | Yes |
| Delete others' task | Yes | No |
| Bulk update own tasks | Yes | Yes |
| Bulk update others' tasks | Yes | No |
| Manage assignees (own tasks) | Yes | Yes |
| Manage dependencies (own tasks) | Yes | Yes |

### Key Differences

- **Admin**: Full access to all resources. Can manage users and modify any task.
- **Member**: Can only modify tasks they created (`created_by` matches their user ID).

## Usage Examples

### Register and Login
```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secret", "full_name": "John Doe"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -d "username=user@example.com&password=secret"
```

### Create Task with Subtask
```bash
# Create parent task
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Main Task", "priority": "high"}'

# Create subtask
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Subtask", "parent_task_id": 1}'
```

### Filter Tasks
```bash
curl -X POST http://localhost:8000/api/v1/tasks/filter \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "status": ["todo", "in_progress"],
    "priority": ["high", "urgent"],
    "logic": "and"
  }'
```

### Add Task Dependency
```bash
# Task 2 depends on Task 1
curl -X POST http://localhost:8000/api/v1/tasks/2/dependencies \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"depends_on_task_id": 1}'
```

## Testing

Run the test suite:
```bash
pytest tests/ -v
```

**Test Coverage (51 tests):**
- Auth: Registration, login, validation errors
- Users: CRUD, RBAC enforcement
- Tasks: Create, read, update, delete, subtasks
- Bulk Operations: Mass updates with permission checks
- Filters: Status, priority, AND/OR logic
- Dependencies: Add/remove, circular detection, completion validation
- Assignees: Add/remove team members

## Design Decisions

- **Repository Pattern**: Abstracts data access, making it easy to switch databases
- **Service Layer**: Encapsulates business logic, keeping routes thin
- **Generic Base Classes**: Reduces code duplication across repositories
- **Async/Await**: All database operations are async for better performance
- **Dependency Injection**: FastAPI's `Depends()` for clean, testable code
