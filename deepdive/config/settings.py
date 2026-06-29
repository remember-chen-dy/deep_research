"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings
from functools import lru_cache
# from baseModel import BaseModelSettings
from pydantic import Field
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
    llm_model: str = Field(..., description="LLM model name")
    
    # Search
    tavily_api_key: str = ""

    # Database
    database_url: str = Field(..., description="Database connection URL")

    # Agent limits
    max_concurrent_agents: int = 3
    max_iterations: int = 3

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "allow"}


@lru_cache
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()
