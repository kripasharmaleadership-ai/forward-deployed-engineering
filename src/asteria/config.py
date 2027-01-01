"""Settings from environment variables or a local .env file. Nothing secret has a default."""

from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

from asteria.errors import ConfigurationError

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
CONTAINER_HOSTS = {"db"}  # The name of the database in compose.yaml.
MARKS = ("/.dockerenv", "/run/.containerenv")  # Docker and Podman create one of these.


def in_a_container() -> bool:
    return any(Path(mark).exists() for mark in MARKS)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="ASTERIA_", env_file=".env", extra="ignore")

    # Only local use exists today. A hosted mode needs real sign-in first.
    environment: Literal["local"] = "local"
    db_host: str = "127.0.0.1"
    db_port: int = 55432
    db_name: str = "asteria"
    db_user: str = "asteria"
    db_password: SecretStr = SecretStr("")
    # Inside a container, "this computer" is the container. compose.yaml limits who can reach it.
    runtime: Literal["native", "container"] = "native"
    telemetry: Literal["off", "stdout"] = "off"
    # For practice with waiting: some drafts take longer, and the mode is shown as "mock-delayed".
    draft_delay_ms: Annotated[int, Field(ge=0, le=20_000)] = 0
    draft_delay_every: Annotated[int, Field(ge=1)] = 20
    sample_data: Path = Path(__file__).resolve().parents[2] / "sample-data"

    def web_host(self) -> str:
        """The address to listen on."""
        self._check_runtime()
        return "0.0.0.0" if self.runtime == "container" else "127.0.0.1"  # noqa: S104

    def _check_runtime(self) -> None:
        if self.runtime == "container" and not in_a_container():
            raise ConfigurationError(
                "Container mode works only inside a container.",
                "Remove ASTERIA_RUNTIME from your settings.",
            )

    def database_url(self, name: str | None = None) -> URL:
        if not self.db_password.get_secret_value():
            raise ConfigurationError(
                "No database password is set.",
                "Copy .env.example to .env and set ASTERIA_DB_PASSWORD.",
            )
        self._check_runtime()
        if self.runtime == "container" and self.db_host not in CONTAINER_HOSTS:
            raise ConfigurationError(
                "In a container, this version works only with the database in compose.yaml.",
                "Set ASTERIA_DB_HOST to db.",
            )
        if self.runtime == "native" and self.db_host not in LOCAL_HOSTS:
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
