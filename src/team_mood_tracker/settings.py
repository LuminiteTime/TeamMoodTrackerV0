"""Application settings loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for API and frontend."""

    model_config = SettingsConfigDict(env_prefix="TMT_", extra="ignore")

    database_url: str = Field(default="sqlite:///./team_mood_tracker.db")
    api_base_url: str = Field(default="http://127.0.0.1:8000")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
