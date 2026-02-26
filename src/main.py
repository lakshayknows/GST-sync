"""
GST Sync Backend — Application Entry Point

Creates the FastAPI application, registers routers, middleware,
error handlers, and configures startup behavior.

Run with:
    uvicorn src.main:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config.database import create_tables
from src.config.settings import settings
from src.middleware.error_handler import register_error_handlers
from src.routes.auth_routes import router as auth_router
from src.routes.gst_routes import router as gst_router
from src.utils.logger import get_logger

logger = get_logger(__name__)


# ─── Lifespan (startup/shutdown) ─────────────────────────────────────────────


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup and shutdown events."""
    # Startup
    logger.info(
        "Starting %s [%s]",
        settings.app_name, settings.app_env,
        extra={
            "user_id": "system",
            "operation": "app_startup",
            "status": "success",
        },
    )
    create_tables()
    logger.info(
        "Database tables created/verified",
        extra={
            "user_id": "system",
            "operation": "db_init",
            "status": "success",
        },
    )

    yield

    # Shutdown
    logger.info(
        "Shutting down %s",
        settings.app_name,
        extra={
            "user_id": "system",
            "operation": "app_shutdown",
            "status": "success",
        },
    )


# ─── FastAPI Application ─────────────────────────────────────────────────────

app = FastAPI(
    title=settings.app_name,
    description=(
        "Production-grade GST Sync Backend Service with JWT authentication, "
        "RBAC, retry logic, structured logging, and layered architecture."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# ─── CORS Middleware ──────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Error Handlers ──────────────────────────────────────────────────────────

register_error_handlers(app)

# ─── Register Routers ────────────────────────────────────────────────────────

app.include_router(auth_router, prefix="/api/v1")
app.include_router(gst_router, prefix="/api/v1")


# ─── Health Check ─────────────────────────────────────────────────────────────


@app.get(
    "/health",
    tags=["Health"],
    summary="Health check",
    description="Returns the health status of the API service.",
)
async def health_check():
    """Basic health check endpoint."""
    return {
        "success": True,
        "data": {
            "status": "healthy",
            "service": settings.app_name,
            "environment": settings.app_env,
        },
    }
