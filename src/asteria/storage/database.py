"""Connections, migrations, and the guarded reset."""

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import URL, Connection, Engine, create_engine, text
from sqlalchemy.exc import OperationalError

from asteria.config import Settings
from asteria.errors import ConfigurationError
from asteria.storage.tables import Base

MIGRATIONS = Path(__file__).parent / "migrations"


def open_engine(url: URL) -> Engine:
    return create_engine(
        url,
        # Without this, times arrive in the time zone of the computer that runs the database.
        connect_args={"connect_timeout": 5, "options": "-c timezone=UTC"},
        pool_pre_ping=True,  # After a restart, replace old connections before anyone uses them.
        hide_parameters=True,  # Error messages must not contain notes or source text.
    )


def connect(settings: Settings, name: str | None = None) -> Engine:
    engine = open_engine(settings.database_url(name))
    try:
        with engine.connect():
            pass
    except OperationalError as error:
        engine.dispose()
        # The driver's message can contain connection details, so it is not repeated here.
        raise ConfigurationError(
            f"Could not connect to the database at {settings.db_host}:{settings.db_port}.",
            "Check that PostgreSQL is running and that the settings in .env match it.",
        ) from error
    return engine


def alembic_config(connection: Connection) -> Config:
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS).replace("%", "%%"))
    config.attributes["connection"] = connection
    return config


def migrate(engine: Engine, revision: str = "head") -> None:
    with engine.begin() as connection:
        command.upgrade(alembic_config(connection), revision)


def reset(engine: Engine, settings: Settings, confirm: str | None) -> None:
    """Delete all rows. Settings already limit this to a database on your own computer."""
    if confirm != settings.db_name:
        raise ConfigurationError(
            f"Reset deletes every row in the '{settings.db_name}' database. Nothing was deleted.",
            f"To continue, run: asteria reset --confirm {settings.db_name}",
        )
    names = ", ".join(table.name for table in Base.metadata.sorted_tables)
    with engine.begin() as connection:
        connection.execute(text(f"TRUNCATE {names}"))
