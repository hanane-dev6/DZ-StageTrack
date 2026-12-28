"""Application configuration powered by pydantic-settings."""

from functools import lru_cache
import json
from typing import Annotated

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


def normalize_database_url(url: str) -> str:
    """Normalize PostgreSQL URLs from Render/Neon/Supabase to use psycopg3."""
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    return url


class Settings(BaseSettings):
    """Environment-driven application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application
    APP_NAME: str = "DZ-StageTrack API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "postgresql+psycopg://postgres:postgres@localhost:5432/dz_stagetrack"

    # Security / JWT
    JWT_SECRET_KEY: str = "dev-only-insecure-secret-key-change-in-production-32bytes"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    CORS_ORIGINS: Annotated[list[str], NoDecode] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ]

    # GitHub integration
    GITHUB_API_BASE_URL: str = "https://api.github.com"
    GITHUB_API_TOKEN: str | None = None
    GITHUB_TIMEOUT_SECONDS: float = 8.0
    GITHUB_CACHE_TTL_HOURS: int = 24
    GITHUB_MAX_REPOS: int = 30
    GITHUB_LANGUAGE_REPOS_LIMIT: int = 10

    # Rate limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_AUTH_PER_MINUTE: int = 20
    RATE_LIMIT_GITHUB_PER_MINUTE: int = 10

    # CV rules
    CV_MIN_BIO_LENGTH: int = 10

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def _normalize_db_url(cls, value: str) -> str:
        return normalize_database_url(str(value).strip())

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def _parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, list):
            return [str(item).strip().rstrip("/") for item in value if str(item).strip()]
        raw = str(value).strip()
        if not raw:
            return []
        if raw.startswith("["):
            parsed = json.loads(raw)
            return [str(item).strip().rstrip("/") for item in parsed if str(item).strip()]
        return [item.strip().rstrip("/") for item in raw.split(",") if item.strip()]

    @field_validator("GITHUB_API_TOKEN", mode="before")
    @classmethod
    def _blank_token_to_none(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = str(value).strip()
        return cleaned or None

    @model_validator(mode="after")
    def _validate_production_security(self) -> "Settings":
        env = self.ENVIRONMENT.lower()
        if env == "production":
            if (
                "dev-only" in self.JWT_SECRET_KEY
                or "CHANGE_ME" in self.JWT_SECRET_KEY
                or len(self.JWT_SECRET_KEY) < 32
            ):
                raise ValueError(
                    "JWT_SECRET_KEY must be a strong secret of at least 32 characters in production."
                )
            if "*" in self.CORS_ORIGINS:
                raise ValueError(
                    "Wildcard '*' CORS_ORIGINS is forbidden with credentials in production."
                )
        return self


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
