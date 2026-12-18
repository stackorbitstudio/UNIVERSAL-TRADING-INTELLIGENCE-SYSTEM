
import json
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import (
    BaseSettings,
    NoDecode,
    SettingsConfigDict,
)


class Settings(BaseSettings):
    app_name: str = "Universal Trading Intelligence System"

    environment: str = Field(
        default="development",
        validation_alias="UTIS_ENV",
    )

    api_prefix: str = "/api/v1"

    # Database URL must come from environment configuration.
    database_url: str = Field(
        validation_alias="UTIS_DATABASE_URL",
    )

    redis_url: str = "redis://localhost:6379/0"

    # NoDecode lets our validator handle JSON and comma-separated values.
    cors_origins: Annotated[
        list[str],
        NoDecode,
    ] = ["http://localhost:3000"]

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value):
        if isinstance(value, str):
            try:
                parsed = json.loads(value)
            except json.JSONDecodeError:
                parsed = value.split(",")

            if isinstance(parsed, list):
                return [
                    origin.strip()
                    for origin in parsed
                    if isinstance(origin, str) and origin.strip()
                ]

            return parsed

        return value

    model_config = SettingsConfigDict(
        env_prefix="UTIS_",
        env_file=".env",
        extra="ignore",
    )


settings = Settings()
                
