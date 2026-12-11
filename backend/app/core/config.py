from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
import json

class Settings(BaseSettings):
    app_name: str = "Universal Trading Intelligence System"
    environment: str = Field(
        default="development",
        validation_alias="UTIS_ENV",
    )
    api_prefix: str = "/api/v1"

    # Ab koi default password nahi - .env se hi aayega, warna App start nahi hogi
    database_url: str = Field(validation_alias="UTIS_DATABASE_URL")
    redis_url: str = "redis://localhost:6379/0"
    cors_origins: list[str] = ["http://localhost:3000"]

    # docker-compose se string form me aaye to JSON samajh lega
    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [x.strip() for x in v.split(",")]
        return v

    model_config = SettingsConfigDict(
        env_prefix="UTIS_",
        env_file=".env",
        extra="ignore",
    )

settings = Settings()
