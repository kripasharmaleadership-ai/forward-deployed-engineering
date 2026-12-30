"""Settings from environment variables or a local .env file. Nothing secret has a default."""

from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

from asteria.errors import ConfigurationError

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="ASTERIA_", env_file=".env", extra="ignore")

    # Only local use exists today. A hosted mode needs real sign-in first.
    environment: Literal["local"] = "local"
    db_host: str = "127.0.0.1"
    db_port: int = 55432
    db_name: str = "asteria"
    db_user: str = "asteria"
    db_password: SecretStr = SecretStr("")
    sample_data: Path = Path(__file__).resolve().parents[2] / "sample-data"

    def database_url(self, name: str | None = None) -> URL:
        if not self.db_password.get_secret_value():
            raise ConfigurationError(
                "No database password is set.",
                "Copy .env.example to .env and set ASTERIA_DB_PASSWORD.",
            )
        if self.db_host not in LOCAL_HOSTS:
            raise ConfigurationError(
                "This version works only with a database on your own computer.",
                "Set ASTERIA_DB_HOST to 127.0.0.1.",
            )
        return URL.create(
            "postgresql+psycopg",
            username=self.db_user,
            password=self.db_password.get_secret_value(),
            host=self.db_host,
            port=self.db_port,
            database=name or self.db_name,
        )
