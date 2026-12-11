
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Universal Trading Intelligence System"

    environment: str = Field(
        default="development",
        validation_alias="UTIS_ENV",
    )

    api_prefix: str = "/api/v1"

    database_url: str = (
        "postgresql://utis_user:change_me@localhost:5432/utis_db"
    )

    redis_url: str = "redis://localhost:6379/0"

    cors_origins: list[str] = [
        "http://localhost:3000"
    ]

    model_config = SettingsConfigDict(
        env_prefix="UTIS_",
        env_file=".env",
        extra="ignore",
    )


settings = Settings()
