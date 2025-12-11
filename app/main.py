from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.models import User, Task, TaskAssignee, TaskDependency  # noqa: F401
from app.api.v1 import auth, users, tasks


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="Task Management API", version="1.0.0", lifespan=lifespan)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(tasks.router, prefix="/api/v1/tasks", tags=["Tasks"])


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
