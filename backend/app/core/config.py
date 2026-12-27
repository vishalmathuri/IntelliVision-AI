from functools import lru_cache
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "IntelliVision AI"
    app_env: str = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"
    database_url: str = Field(...)
    cors_origins: list[str] = ["http://localhost:5173"]
    max_upload_size_mb: int = 25
    log_level: str = "INFO"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384
    rag_chunk_size: int = 1200
    rag_chunk_overlap: int = 200
    rag_top_k: int = 5
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "llama3.2:3b"
    ollama_timeout_seconds: float = 180.0
    worker_poll_interval_seconds: int = Field(default=2, ge=1, le=60)
    worker_lease_seconds: int = Field(default=900, ge=60, le=86400)
    auth_enabled: bool = True
    registration_enabled: bool = False
    jwt_secret: str = Field(default="", repr=False)
    access_token_minutes: int = Field(default=15, ge=5, le=60)
    refresh_token_days: int = Field(default=14, ge=1, le=30)
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_auth_settings(self):
        if self.auth_enabled and len(self.jwt_secret.encode()) < 32:
            raise ValueError(
                "JWT_SECRET must contain at least 32 bytes when AUTH_ENABLED=true."
            )
        if self.app_env == "production" and not self.auth_enabled:
            raise ValueError("Authentication cannot be disabled in production.")
        if self.registration_enabled and not self.auth_enabled:
            raise ValueError("REGISTRATION_ENABLED requires AUTH_ENABLED.")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
