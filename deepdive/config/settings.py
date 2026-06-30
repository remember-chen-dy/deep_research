"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings
from functools import lru_cache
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

    # Critique Agent (Haiku 模型，用于自我纠错)
    critique_model: str = Field(default="claude-haiku-4-5-20251001", description="Critique agent model name")

    # Search
    tavily_api_key: str = ""

    # Redis (语义缓存)
    redis_url: str = Field(default="redis://localhost:6379/0", description="Redis connection URL")

    # Embedding model (用于语义缓存的向量化)
    embedding_model: str = Field(
        default="BAAI/bge-small-zh-v1.5",
        description="Sentence-transformers model for semantic cache embeddings",
    )
    cache_similarity_threshold: float = Field(
        default=0.5,
        description="Minimum cosine similarity to consider a cache hit (0-1)",
    )
    cache_ttl_seconds: int = Field(
        default=3600,
        description="Cache entry TTL in seconds",
    )

    # Database
    database_url: str = Field(..., description="Database connection URL")

    # LangSmith
    langchain_tracing_v2: bool = Field(default=True, description="Enable LangSmith tracing")
    langchain_api_key: str = Field(default="", description="LangSmith API key")
    langchain_project: str = Field(default="deepdive", description="LangSmith project name")

    # Agent limits
    max_concurrent_agents: int = 3
    max_iterations: int = 3

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "allow"}


@lru_cache
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()
