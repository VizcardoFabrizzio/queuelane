"""Application settings loaded from environment variables and an optional .env file."""

from functools import lru_cache
from typing import Literal, Self
from urllib.parse import quote_plus, urlparse

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Validated runtime configuration for the API and workers."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_env: Literal["development", "test", "production"] = "development"
    http_port: int = Field(default=8000, ge=1, le=65535)
    metrics_port: int = Field(default=9090, ge=1, le=65535)
    log_level: Literal["debug", "info", "warning", "error", "critical"] = "info"
    enable_docs: bool = True

    db_host: str = "localhost"
    db_port: int = Field(default=5432, ge=1, le=65535)
    db_user: str = "queuelane"
    db_password: str = "queuelane"
    db_name: str = "queuelane"

    redis_url: str = "redis://localhost:6379/0"
    redis_cache_url: str = "redis://localhost:6379/1"

    api_key_rate_limit_per_minute: int = Field(default=120, ge=1, le=100_000)
    max_body_bytes: int = Field(default=131_072, ge=1_024, le=10_485_760)
    max_payload_bytes: int = Field(default=16_384, ge=1, le=1_048_576)

    job_default_max_retries: int = Field(default=3, ge=0, le=10)
    job_max_retries: int = Field(default=10, ge=0, le=10)
    job_default_timeout_seconds: int = Field(default=30, ge=1, le=60)
    job_max_timeout_seconds: int = Field(default=60, ge=1, le=60)

    webhook_allow_private: bool = False
    worker_concurrency: int = Field(default=4, ge=1, le=16)
    worker_metrics_port: int = Field(default=9101, ge=1, le=65535)
    retry_backoff_base_seconds: int = Field(default=5, ge=1, le=300)
    retry_backoff_max_seconds: int = Field(default=300, ge=1, le=3600)
    retention_days: int = Field(default=30, ge=1, le=365)

    @field_validator("redis_url", "redis_cache_url")
    @classmethod
    def validate_redis_url(cls, value: str) -> str:
        parsed = urlparse(value)
        if parsed.scheme not in {"redis", "rediss"} or not parsed.hostname:
            raise ValueError("must be a redis:// or rediss:// URL with a hostname")
        return value

    @model_validator(mode="after")
    def validate_cross_field_limits(self) -> Self:
        if self.job_default_max_retries > self.job_max_retries:
            raise ValueError("JOB_DEFAULT_MAX_RETRIES must be <= JOB_MAX_RETRIES")
        if self.job_default_timeout_seconds > self.job_max_timeout_seconds:
            raise ValueError("JOB_DEFAULT_TIMEOUT_SECONDS must be <= JOB_MAX_TIMEOUT_SECONDS")
        if self.retry_backoff_base_seconds > self.retry_backoff_max_seconds:
            raise ValueError("RETRY_BACKOFF_BASE_SECONDS must be <= RETRY_BACKOFF_MAX_SECONDS")
        if self.max_payload_bytes > self.max_body_bytes:
            raise ValueError("MAX_PAYLOAD_BYTES must be <= MAX_BODY_BYTES")
        return self

    @property
    def database_url(self) -> str:
        user = quote_plus(self.db_user)
        password = quote_plus(self.db_password)
        return (
            f"postgresql+psycopg://{user}:{password}@{self.db_host}:{self.db_port}/{self.db_name}"
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the process-wide settings instance."""

    return Settings()
