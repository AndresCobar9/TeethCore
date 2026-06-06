"""
TeethCore — Main FastAPI application entry point.

Configures CORS, mounts routers, wires up permission overrides,
and creates database tables on startup.
"""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.deps import get_current_user
from app.api.v1.router import router as v1_router
from app.config import get_settings
from app.core import permissions
from app.database import async_engine
from app.models import Base  # noqa: F401 — ensures all models are registered


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application lifespan: create tables on startup, dispose engine on shutdown."""
    # Create all tables (dev convenience — use Alembic in production)
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await async_engine.dispose()


app = FastAPI(
    title=settings.app_name,
    description="API para gestión de clínicas dentales — SaaS multi-tenant",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# CORS — configured for Angular frontend
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Clinic-Id"],
)

# ---------------------------------------------------------------------------
# Wire permission stub to the real dependency
# ---------------------------------------------------------------------------
permissions._get_current_user_stub = get_current_user  # type: ignore[assignment]

# ---------------------------------------------------------------------------
# Mount routers
# ---------------------------------------------------------------------------
app.include_router(v1_router)


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.get("/health", tags=["Health"])
async def health_check() -> dict:
    return {"status": "healthy", "app": settings.app_name}
