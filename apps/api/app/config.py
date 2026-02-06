"""Application configuration using Pydantic Settings."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Database
    database_url: str = "sqlite:///./data/fiction_studio.db"

    # vLLM Local Inference
    vllm_endpoint: str = "http://vllm:8000"
    vllm_model: str = "qwen"

    # Embeddings
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_dimension: int = 384  # all-MiniLM-L6-v2 dimension

    # Chunking
    chunk_size: int = 512
    chunk_overlap: int = 50

    # Retrieval
    retrieval_top_k: int = 5

    # Optional: xAI Cloud Provider
    xai_api_key: str | None = None
    xai_model: str = "grok-2-latest"
    xai_endpoint: str = "https://api.x.ai/v1"

    # Provider Mode
    provider_mode: Literal["local_only", "hybrid"] = "local_only"

    # Data directories
    data_dir: str = "./data"
    prompts_dir: str = "./prompts"

    # Debug mode
    debug: bool = False

    # API settings
    api_title: str = "Fiction Studio API"
    api_version: str = "1.0.0"
    cors_origins: list[str] = ["http://localhost:3000"]


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
