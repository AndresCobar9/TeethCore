"""
Application configuration loaded from environment variables.

Uses Pydantic BaseSettings for automatic validation and .env loading.
Supports separate DB credential fields to avoid URL-encoding issues
with special characters in passwords (common in Cloud SQL).
"""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application settings. Values are read from environment variables
    or a `.env` file located in the backend root directory."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # --- Application ---
    app_name: str = "TeethCore"
    app_env: str = "development"
    debug: bool = True

    # --- Database (individual fields — avoids URL-encoding issues) ---
    db_driver: str = "sqlite+aiosqlite"
    db_host: str = ""
    db_port: int = 3306
    db_user: str = ""
    db_password: str = ""
    db_name: str = "teethcore"

    # Fallback: direct URL (used only if db_host is empty)
    database_url: str = "sqlite+aiosqlite:///./teethcore.db"

    # --- Security / JWT ---
    secret_key: str = "CHANGE-ME-to-a-random-64-char-string"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # --- CORS ---
    cors_origins: List[str] = ["http://localhost:4200"]

    # --- First Master User ---
    first_master_email: str = "admin@teethcore.com"
    first_master_password: str = "Admin123!"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def is_sqlite(self) -> bool:
        if self.db_host:
            return False
        return self.database_url.startswith("sqlite")

    @property
    def is_mysql(self) -> bool:
        return "mysql" in self.db_driver

    @property
    def uses_individual_db_fields(self) -> bool:
        """True when DB connection is built from individual fields."""
        return bool(self.db_host)


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance — reads from env/file only once."""
    return Settings()
