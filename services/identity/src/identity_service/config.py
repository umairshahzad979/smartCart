from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings read from environment variables that start with IDENTITY_."""

    model_config = SettingsConfigDict(env_prefix="IDENTITY_")

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
