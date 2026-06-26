"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from .env file."""

    # App
    app_name: str = "DeepDive"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000
    log_level: str = "INFO"

    # LLM
    openai_base_url: str = ""
    openai_api_key: str = ""
    llm_model: str = "mimo-v2.5-pro"
    
    # Search
    tavily_api_key: str = ""

    # Database
    database_url: str = "sqlite+aiosqlite:///./data/deepdive.db"

    # Agent limits
    max_concurrent_agents: int = 3
    max_iterations: int = 3

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()
