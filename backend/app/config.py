"""Application configuration loaded from environment variables.

Centralised so every component (API, agents, RAG, orchestrator) reads the
same settings instance. Designed so the same code runs locally with a
``.env`` file and on AWS ECS/Lambda where SSM Parameter Store injects
the values via the task definition.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for SolutionForge backend."""

    model_config = SettingsConfigDict(env_file=".env", env_prefix="SF_", extra="ignore")

    # --- LLM / Bedrock ---
    aws_region: str = "us-east-1"
    bedrock_model_id: str = "anthropic.claude-3-5-sonnet-20241022-v2:0"
    bedrock_embed_model_id: str = "amazon.titan-embed-text-v2:0"
    bedrock_temperature: float = 0.2
    bedrock_max_tokens: int = 4096

    # --- Qdrant vector store ---
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str | None = None
    qdrant_collection: str = "aws_reference"

    # --- Postgres for session state ---
    database_url: str = "postgresql://solutionforge:solutionforge@localhost:5432/solutionforge"

    # --- RAG ---
    rag_chunk_size: int = 800
    rag_chunk_overlap: int = 120
    rag_top_k: int = 6

    # --- App ---
    app_env: Literal["local", "dev", "prod"] = "local"
    log_level: str = "INFO"
    cors_origins: list[str] = ["http://localhost:3000"]

    # --- Cost estimator ---
    aws_pricing_region: str = "us-east-1"


@lru_cache
def get_settings() -> Settings:
    """Cached settings accessor — avoids re-parsing env on every call."""
    return Settings()
