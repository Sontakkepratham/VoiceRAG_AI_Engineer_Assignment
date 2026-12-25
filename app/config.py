from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    groq_api_key: str = Field(min_length=1)
    tavily_api_key: str = Field(min_length=1)
    groq_model: str = "openai/gpt-oss-20b"
    stt_model: str = "whisper-large-v3-turbo"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    similarity_threshold: float = Field(default=0.55, ge=-1.0, le=1.0)
    top_k: int = Field(default=3, ge=1, le=20)
    allowed_domains: tuple[str, ...] = (
        "docs.aws.amazon.com",
        "learn.microsoft.com",
        "developer.mozilla.org",
    )
    max_query_chars: int = Field(default=500, ge=1, le=5000)
    max_audio_bytes: int = Field(default=20 * 1024 * 1024, ge=1024)
    cache_ttl_seconds: int = Field(default=60, ge=0, le=86400)
    request_timeout_seconds: float = Field(default=20.0, gt=0, le=300)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
