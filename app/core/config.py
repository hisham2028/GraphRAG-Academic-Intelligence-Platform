from functools import lru_cache
from typing import List, Optional, Tuple

from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    This centralizes configuration for databases, Redis/Celery, vector/graph DBs,
    S3, and LLM API keys. Use a .env file for local development.
    """

    # App
    app_name: str = "GraphRAG Academic Intelligence Platform"
    debug: bool = False
    allowed_origins: List[str] = ["*"]

    # Postgres (async SQLAlchemy)
    pg_user: str = "postgres"
    pg_password: str = "postgres"
    pg_host: str = "db"
    pg_port: int = 5432
    pg_db: str = "graphrag"
    database_url: Optional[str] = None

    # Redis (used for Celery broker + result backend)
    redis_host: str = "redis"
    redis_port: int = 6379
    redis_db: int = 0

    # Neo4j
    neo4j_uri: str = "bolt://neo4j:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "neo4j"

    # Vector DB (Qdrant / Chroma)
    qdrant_url: str = "http://qdrant:6333"
    chroma_url: Optional[str] = None

    # Object storage / S3-compatible
    s3_endpoint: Optional[str] = None
    s3_bucket: Optional[str] = None
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None

    # LLM / API keys
    llm_api_key: Optional[str] = None

    # Celery (can override to point to Redis or other broker)
    celery_broker_url: Optional[str] = None
    celery_result_backend: Optional[str] = None

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def async_database_url(self) -> str:
        """Return SQLAlchemy async DB URL, building from components if needed."""
        if self.database_url:
            return self.database_url
        return (
            f"postgresql+asyncpg://{self.pg_user}:{self.pg_password}@{self.pg_host}:"
            f"{self.pg_port}/{self.pg_db}"
        )

    @property
    def redis_url(self) -> str:
        """Return a Redis URL suitable for Celery broker/backend."""
        if self.celery_broker_url:
            return self.celery_broker_url
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def neo4j_auth(self) -> Tuple[str, str]:
        return (self.neo4j_user, self.neo4j_password)


@lru_cache()
def get_settings() -> Settings:
    return Settings()
