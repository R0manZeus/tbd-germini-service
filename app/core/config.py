"""Stateless Gemini provider service configuration."""
from functools import lru_cache
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    app_env: Literal["development", "test", "staging", "production"] = "development"
    log_level: str = "INFO"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"

    @model_validator(mode="after")
    def validate_production(self):
        if self.app_env in {"staging", "production"} and not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is required outside development/test")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
