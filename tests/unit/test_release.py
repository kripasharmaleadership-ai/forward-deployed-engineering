"""What a release may reach, and what it is made of."""

import re
import tomllib
from pathlib import Path

import pytest
from pydantic import SecretStr, ValidationError

from asteria import __version__, config
from asteria.config import Settings
from asteria.errors import ConfigurationError

ROOT = Path(__file__).resolve().parents[2]


def _pins(name: str) -> set[str]:
    text = (ROOT / name).read_text("utf-8")
    return set(re.findall(r"^[a-z0-9\[\]._-]+==[^ ;\\]+", text, re.MULTILINE))


def _container(host: str) -> Settings:
    return Settings(runtime="container", db_host=host, db_password=SecretStr("x"), _env_file=None)


def test_container_mode_does_not_start_outside_a_container(monkeypatch: pytest.MonkeyPatch) -> None:
    """Otherwise one setting would open the application to the network."""
    monkeypatch.setattr(config, "in_a_container", lambda: False)
    with pytest.raises(ConfigurationError):
        _container("db").web_host()
    with pytest.raises(ConfigurationError):
        _container("db").database_url()


def test_container_mode_reaches_only_its_own_database(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(config, "in_a_container", lambda: True)
    assert _container("db").database_url().host == "db"
    assert _container("db").web_host() == "0.0.0.0"  # noqa: S104 - compose.yaml limits it
    for other in ("db.example.com", "10.0.0.5", "127.0.0.1"):
        with pytest.raises(ConfigurationError):
            _container(other).database_url()


def test_native_mode_is_unchanged() -> None:
    settings = Settings(db_host="db", db_password=SecretStr("x"), _env_file=None)
    assert settings.web_host() == "127.0.0.1"
    with pytest.raises(ConfigurationError):
        settings.database_url()


def test_practice_delay_has_a_limit() -> None:
    with pytest.raises(ValidationError):
        Settings(draft_delay_ms=60_000, _env_file=None)


def test_version_is_written_once_in_each_place() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))["project"]
    assert project["version"] == __version__


def test_the_image_installs_the_same_versions_that_were_tested() -> None:
    image = _pins("requirements-app.lock")
    assert len(image) > 10
    assert image <= _pins("requirements.lock")


def test_ports_are_published_to_this_computer_only() -> None:
    text = (ROOT / "compose.yaml").read_text("utf-8")
    ports = re.findall(r'^\s+- "([^"]*:\d+)"$', text, re.MULTILINE)
    assert ports
    assert all(port.startswith("127.0.0.1:") for port in ports)
