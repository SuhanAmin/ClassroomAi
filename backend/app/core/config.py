import os
import sys
from pydantic_settings import BaseSettings
from typing import List

# Ensure local bin directory (with ffmpeg.exe) is in PATH for whisper/chatterbox
_base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_bin_dir = os.path.join(_base_dir, "app", "bin")
if os.path.exists(_bin_dir) and _bin_dir not in os.environ["PATH"]:
    os.environ["PATH"] = _bin_dir + os.pathsep + os.environ["PATH"]



class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    # Application
    APP_NAME: str = "Lecture Intelligence Platform"
    DEBUG: bool = False
    API_PREFIX: str = "/api"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/lecture_ai"

    # JWT
    JWT_SECRET_KEY: str = "change-this-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    USE_CELERY: bool = False

    # LLM (OpenRouter)
    LLM_API_KEY: str = ""
    LLM_BASE_URL: str = "https://openrouter.ai/api/v1"
    LLM_MODEL: str = "google/gemma-4-31b-it:free"

    # Whisper
    WHISPER_MODEL_SIZE: str = "base"

    # Fish Audio API Key
    FISH_AUDIO_API_KEY: str = ""

    # Embeddings
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384

    # Storage
    STORAGE_TYPE: str = "local"
    STORAGE_BASE_PATH: str = "./storage"

    # Vector Store
    VECTOR_STORE_TYPE: str = "faiss"
    VECTOR_STORE_PATH: str = "./storage/vectors"

    # LiveKit (Video Conferencing)
    LIVEKIT_API_KEY: str = ""
    LIVEKIT_API_SECRET: str = ""
    LIVEKIT_URL: str = "ws://localhost:7880"

    # CORS
    CORS_ORIGINS: str = "http://localhost:5173"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
