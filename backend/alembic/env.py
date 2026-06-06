"""
Alembic environment configuration for async SQLAlchemy.

This env.py reads the database URL from app/config.py (via URL.create()
for safe password handling) and runs migrations in async mode.
"""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import URL
from sqlalchemy.ext.asyncio import async_engine_from_config

from app.config import get_settings
from app.models import Base  # noqa: F401 — import all models for autogenerate

# Alembic Config object
config = context.config

# Set up logging from alembic.ini
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Target metadata for autogenerate
target_metadata = Base.metadata

# ---------------------------------------------------------------------------
# Build the database URL from app settings
# ---------------------------------------------------------------------------
settings = get_settings()


def _get_url() -> str | URL:
    """Build the SYNC database URL for Alembic migrations.

    Alembic runs migrations synchronously, so we need to swap the async
    driver for its sync counterpart:
      - mysql+asyncmy  →  mysql+pymysql
      - sqlite+aiosqlite  →  sqlite
    """
    if settings.uses_individual_db_fields:
        # Swap async driver for sync
        driver = settings.db_driver
        if "asyncmy" in driver:
            driver = "mysql+pymysql"
        elif "asyncpg" in driver:
            driver = "postgresql+psycopg2"

        return URL.create(
            drivername=driver,
            username=settings.db_user,
            password=settings.db_password,
            host=settings.db_host,
            port=settings.db_port,
            database=settings.db_name,
        )

    # Fallback: raw URL (SQLite)
    url = settings.database_url
    if "aiosqlite" in url:
        url = url.replace("sqlite+aiosqlite", "sqlite")
    return url


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode — generates SQL without connecting."""
    url = _get_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode — connects to the database."""
    url = _get_url()

    from sqlalchemy import create_engine, pool

    # Cloud SQL MySQL with caching_sha2_password requires SSL for pymysql
    connect_args: dict = {}
    if settings.is_mysql:
        import ssl
        ssl_ctx = ssl.create_default_context()
        ssl_ctx.check_hostname = False
        ssl_ctx.verify_mode = ssl.CERT_NONE
        connect_args["ssl"] = ssl_ctx

    connectable = create_engine(
        url,
        poolclass=pool.NullPool,
        connect_args=connect_args,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
