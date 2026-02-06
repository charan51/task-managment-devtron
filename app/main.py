from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import init_db, close_db

# 1. IMPORT ALL ROUTERS
from app.auth.router import router as auth_router
from app.usermanagement.router import router as usermanagement_router
from app.taskmanagement.router import router as taskmanagement_router
from app.dashboard.router import router as dashboard_router
from app.notifications.router import router as notifications_router
from app.auditlog.router import router as auditlog_router
from app.integrations.sso.router import router as sso_integration_router
from app.onboarding.router import router as onboarding_router

# 2. IMPORT ALL DOCUMENT MODELS
from app.auth.models import User as AuthUser
from app.usermanagement.models import User as UserManagementUser
from app.taskmanagement.models import Task, TaskHistory
from app.dashboard.models import Task as DashboardTask, User as DashboardUser
from app.notifications.models import Notification
from app.auditlog.models import AuditLog
from app.onboarding.models import OnboardingTask, OnboardingTaskAuditEntry

# 3. LIST ALL DOCUMENT MODELS (deduplicated)
ALL_DOCUMENT_MODELS = [
    AuthUser,
    UserManagementUser,
    Task,
    TaskHistory,
    DashboardTask,
    DashboardUser,
    Notification,
    AuditLog,
    OnboardingTask,
    OnboardingTaskAuditEntry,
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle - startup and shutdown."""
    # Startup: Initialize database with all document models
    await init_db(ALL_DOCUMENT_MODELS)
    yield
    # Shutdown: Close database connection
    await close_db()


app = FastAPI(
    title="Delhi Task Management System",
    description="A simple task management system where users can create, assign, and track tasks with role-based access control.",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS for Angular frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 4. INCLUDE ALL ROUTERS
app.include_router(auth_router)
app.include_router(usermanagement_router)
app.include_router(taskmanagement_router)
app.include_router(dashboard_router)
app.include_router(notifications_router)
app.include_router(auditlog_router)
app.include_router(sso_integration_router)
app.include_router(onboarding_router)


@app.get("/api/health")
async def health_check():
    """Health check endpoint to verify API is running."""
    return {"status": "healthy", "service": "Delhi Task Management System"}
