"""
Async SQLAlchemy engine and session configuration.

Supports SQLite (dev), MySQL (Cloud SQL), and PostgreSQL.
When db_host is set in config, builds the URL programmatically via
sqlalchemy.URL.create() to safely handle passwords with special characters.
"""

from collections.abc import AsyncGenerator

from sqlalchemy import URL
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import get_settings

settings = get_settings()


# ---------------------------------------------------------------------------
# Build the connection URL
# ---------------------------------------------------------------------------
def _build_url() -> str | URL:
    """Construct the database URL from config.

    Uses URL.create() when individual DB fields are provided (safest for
    passwords with special characters like @, #, {, }).
    Falls back to the raw `database_url` string for SQLite / simple URLs.
    """
    if settings.uses_individual_db_fields:
        return URL.create(
            drivername=settings.db_driver,
            username=settings.db_user,
            password=settings.db_password,
            host=settings.db_host,
            port=settings.db_port,
            database=settings.db_name,
        )
    return settings.database_url


# ---------------------------------------------------------------------------
# Engine configuration
# ---------------------------------------------------------------------------
_engine_kwargs: dict = {
    "echo": settings.debug,
}

if settings.is_sqlite:
    _engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    # MySQL / PostgreSQL connection pool
    _engine_kwargs["pool_size"] = 20
    _engine_kwargs["max_overflow"] = 10
    _engine_kwargs["pool_recycle"] = 1800  # recycle connections every 30 min (Cloud SQL)
    # Note: pool_pre_ping disabled — asyncmy's ping() has a signature
    # incompatibility with SQLAlchemy. pool_recycle handles stale connections.

async_engine = create_async_engine(_build_url(), **_engine_kwargs)

AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency: yields an async DB session and ensures cleanup."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
