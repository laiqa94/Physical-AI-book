from pydantic import Field
from pydantic_settings import BaseSettings
from typing import Optional
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    """
    # API Keys
    cohere_api_key: str = Field(..., env="COHERE_API_KEY")
    qdrant_api_key: str = Field(..., env="QDRANT_API_KEY")
    qdrant_url: str = Field(..., env="QDRANT_URL")
    neon_database_url: str = Field(..., env="NEON_DATABASE_URL")

    # Application Configuration
    app_env: str = Field(default="development", env="APP_ENV")
    secret_key: str = Field(..., env="SECRET_KEY")
    debug: bool = Field(default=True, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")

    # Database Configuration
    database_url: str = Field(default="", env="DATABASE_URL")

    # Qdrant Configuration
    qdrant_host: str = Field(default="localhost", env="QDRANT_HOST")
    qdrant_port: int = Field(default=6333, env="QDRANT_PORT")

    # Application Settings
    max_context_length: int = Field(default=3000, env="MAX_CONTEXT_LENGTH")
    embedding_batch_size: int = Field(default=10, env="EMBEDDING_BATCH_SIZE")

    # Cohere Settings
    cohere_model: str = Field(default="command-r-plus", env="COHERE_MODEL")
    cohere_embed_model: str = Field(default="embed-multilingual-v3.0", env="COHERE_EMBED_MODEL")

    # RAG Settings
    rag_top_k: int = Field(default=5, env="RAG_TOP_K")
    rag_min_score: float = Field(default=0.5, env="RAG_MIN_SCORE")

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def is_development(self) -> bool:
        """Check if running in development environment"""
        return self.app_env.lower() == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production environment"""
        return self.app_env.lower() == "production"

    def get_database_url(self) -> str:
        """Get the database URL, using environment variable or default"""
        return self.database_url or self.neon_database_url


# Create a singleton instance of settings
settings = Settings()

# Validate that required API keys are present
if not settings.cohere_api_key:
    raise ValueError("COHERE_API_KEY environment variable is required")

if not settings.qdrant_api_key:
    raise ValueError("QDRANT_API_KEY environment variable is required")

if not settings.neon_database_url:
    raise ValueError("NEON_DATABASE_URL environment variable is required")