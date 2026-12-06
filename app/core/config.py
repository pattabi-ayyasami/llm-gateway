from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "Principal LLM Gateway"
    primary_model: str = "qwen2.5:3b"
    fallback_model: str = "llama3.1:8b"
    ollama_base_url: str = "http://localhost:11434/v1"
    connect_timeout_sec: float = 2.0
    read_timeout_sec: float = 15.0
    redis_url: str = "redis://localhost:6379/0"

settings = Settings()
