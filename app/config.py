from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    groq_api_key: str
    tavily_api_key: str
    groq_model: str = "openai/gpt-oss-20b"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    similarity_threshold: float = 0.55
    top_k: int = 3
    allowed_domains: tuple[str, ...] = (
        "docs.aws.amazon.com",
        "learn.microsoft.com",
        "developer.mozilla.org",
    )
    max_query_chars: int = 500
    cache_ttl_seconds: int = 60
    request_timeout_seconds: float = 20.0
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

@lru_cache
def get_settings() -> Settings:
    return Settings()
