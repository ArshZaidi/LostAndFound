"""Environment-based configuration. No secrets are hardcoded."""
from __future__ import annotations

from functools import lru_cache
from typing import List, Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "Campus Lost & Found API"
    app_version: str = "1.0.0"
    api_prefix: str = "/api"

    # CORS — default to the local NiceGUI frontend
    cors_origins: List[str] = Field(
        default_factory=lambda: ["http://localhost:8080", "http://127.0.0.1:8080"]
    )

    # Upload limits
    max_image_bytes: int = 8 * 1024 * 1024  # 8 MB
    min_image_dimension: int = 32
    max_image_dimension: int = 8000
    allowed_image_formats: List[str] = Field(
        default_factory=lambda: ["JPEG", "PNG", "WEBP", "BMP"]
    )

    # Optional OCR
    ocr_enabled: bool = True
    ocr_language: str = "eng"

    # Optional LLM provider (assistant only). Never required.
    llm_provider: Optional[str] = None  # e.g. "openai"
    llm_api_key: Optional[str] = None
    llm_base_url: Optional[str] = None
    llm_model: Optional[str] = None
    llm_timeout_seconds: float = 10.0

    log_level: str = "INFO"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_origins(cls, v):
        if isinstance(v, str):
            return [o.strip() for o in v.split(",") if o.strip()]
        return v


@lru_cache
def get_settings() -> Settings:
    return Settings()