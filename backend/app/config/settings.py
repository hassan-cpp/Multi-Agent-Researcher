from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    llm_provider: Literal["anthropic", "openai"] = "anthropic"
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    openai_base_url: str = ""

    anthropic_model: str = "claude-sonnet-4-5"
    openai_model: str = "gpt-4o-mini"

    tavily_api_key: str = ""

    host: str = "0.0.0.0"
    port: int = 8000
    log_level: str = "INFO"

    max_research_retries: int = Field(default=3, ge=1, le=5)
    confidence_threshold: float = Field(default=6.0, ge=0.0, le=10.0)


settings = Settings()
