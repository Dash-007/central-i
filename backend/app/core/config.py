from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str = "postgresql+asyncpg://central_i:changeme@localhost:5432/central_i_db"
    redis_url: str = "redis://localhost:6379/0"
    secret_key: str = "changeme"
    debug: bool = False
    log_level: str = "INFO"
    ollama_base_url: str = "http://localhost:11434"


settings = Settings()
