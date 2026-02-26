"""
Application Settings Module

Loads configuration from environment variables using pydantic-settings.
All secrets and configuration values are externalized via .env file.
No hardcoded secrets. Fails fast if required secrets are missing or weak.
"""

from pydantic_settings import BaseSettings
from pydantic import Field, field_validator


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    # JWT Configuration — secret is REQUIRED, no default, no fallback
    jwt_secret: str = Field(
        ...,
        alias="JWT_SECRET",
        min_length=32,
        description="JWT signing secret. Must be at least 32 characters.",
    )

    @field_validator("jwt_secret")
    @classmethod
    def validate_jwt_secret(cls, v: str) -> str:
        """Reject weak or placeholder JWT secrets."""
        weak_secrets = {
            "secret", "changeme", "password", "jwt_secret",
            "your-secret-key", "change-this", "test", "dev",
        }
        if v.lower() in weak_secrets:
            raise ValueError(
                "JWT_SECRET is too weak. Use a cryptographically "
                "random string (e.g. openssl rand -hex 32)"
            )
        return v

    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expiration_minutes: int = Field(default=30, alias="JWT_EXPIRATION_MINUTES")

    # Database Configuration
    database_url: str = Field(
        default="sqlite:///./gst_sync.db", alias="DATABASE_URL"
    )

    # External API Configuration
    api_timeout: int = Field(default=10, alias="API_TIMEOUT")
    api_max_retries: int = Field(default=3, alias="API_MAX_RETRIES")
    api_retry_delay: float = Field(default=1.0, alias="API_RETRY_DELAY")

    # Application
    app_name: str = Field(default="GST-Sync-Backend", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=False, alias="DEBUG")

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "populate_by_name": True,
    }


# Singleton settings instance
settings = Settings()
