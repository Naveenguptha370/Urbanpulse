"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Centralized settings for UrbanPulse API."""

    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "UrbanPulse"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "urbanpulse"
    DATABASE_URL: str = "postgresql+psycopg://postgres:postgres@localhost:5432/urbanpulse"

    JWT_SECRET_KEY: str = "urbanpulse-dev-secret-change-in-production-min-32-chars"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    FRONTEND_ORIGIN: str = "http://localhost:5173"
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_MB: int = 5
    RATE_LIMIT_REQUESTS: int = 120
    RATE_LIMIT_WINDOW_SECONDS: int = 60
    TRUST_PROXY_HEADERS: bool = False

    @field_validator("APP_NAME")
    @classmethod
    def validate_app_name(cls, value: str) -> str:
        """Require a useful, bounded service name."""
        normalized = value.strip()
        if not normalized:
            raise ValueError("APP_NAME cannot be blank")
        if len(normalized) > 100:
            raise ValueError("APP_NAME cannot exceed 100 characters")
        return normalized

    @field_validator("JWT_SECRET_KEY")
    @classmethod
    def validate_jwt_secret(cls, value: str) -> str:
        """Prevent accidentally weak JWT signing configuration."""
        if len(value.strip()) < 32:
            raise ValueError("JWT_SECRET_KEY must contain at least 32 characters")
        return value

    @field_validator("MAX_UPLOAD_SIZE_MB")
    @classmethod
    def validate_upload_size(cls, value: int) -> int:
        """Keep upload limits within a safe operational range."""
        if value < 1:
            raise ValueError("MAX_UPLOAD_SIZE_MB must be at least 1")
        if value > 500:
            raise ValueError("MAX_UPLOAD_SIZE_MB cannot exceed 500")
        return value

    @field_validator("RATE_LIMIT_REQUESTS")
    @classmethod
    def validate_rate_limit_requests(cls, value: int) -> int:
        """Require a positive request quota."""
        if value < 1:
            raise ValueError("RATE_LIMIT_REQUESTS must be at least 1")
        return value

    @field_validator("RATE_LIMIT_WINDOW_SECONDS")
    @classmethod
    def validate_rate_limit_window(cls, value: int) -> int:
        """Require a positive rate-limit window."""
        if value < 1:
            raise ValueError("RATE_LIMIT_WINDOW_SECONDS must be at least 1")
        return value

    @property
    def is_production(self) -> bool:
        """Return whether the application is running in production mode."""
        return self.APP_ENV.strip().lower() in {"production", "prod"}


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
