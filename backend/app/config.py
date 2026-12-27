import os
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Support Ticket Triage Copilot"
    app_version: str = "1.0.0"

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    ai_mode: str = "auto"  # auto | openai | mock
    ai_timeout_seconds: int = 25
    ai_max_retries: int = 2
    confidence_threshold: float = 0.70

    database_url: str = (
        "sqlite:////tmp/support_triage.db"
        if os.environ.get("VERCEL")
        else "sqlite:///./support_triage.db"
    )
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def effective_ai_mode(self) -> str:
        mode = self.ai_mode.lower().strip()
        if mode == "mock":
            return "mock"
        if mode == "openai":
            return "openai" if self.openai_api_key.strip() else "mock"
        # auto
        return "openai" if self.openai_api_key.strip() else "mock"


@lru_cache
def get_settings() -> Settings:
    return Settings()
