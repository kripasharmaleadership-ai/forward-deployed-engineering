"""Shared test setup.

Database tests create a temporary database with a random name and delete it afterwards.
They never use the database named in your settings.
"""

import secrets
from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, create_engine, text

from asteria.adapters.mock_provider import MockProvider
from asteria.adapters.synthetic import SOURCE_NAME, build_source
from asteria.config import Settings
from asteria.errors import ConfigurationError
from asteria.services.evidence import EvidenceService
from asteria.services.follow_ups import FollowUpService
from asteria.services.packets import PacketService
from asteria.services.seed import seed
from asteria.services.sync import sync
from asteria.storage.database import connect, migrate, open_engine
from asteria.storage.tables import Base


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings()


@pytest.fixture(scope="session")
def database(settings: Settings) -> Iterator[Engine]:
    try:
        connect(settings, "postgres").dispose()
    except ConfigurationError as error:
        pytest.fail(f"Database tests need PostgreSQL. {error.message} {error.next_action}")
    admin = create_engine(settings.database_url("postgres"), isolation_level="AUTOCOMMIT")
    name = f"asteria_test_{secrets.token_hex(6)}"
    with admin.connect() as connection:
        connection.execute(text(f'CREATE DATABASE "{name}"'))
        # A computer in another time zone must not change any date.
        connection.execute(text(f"ALTER DATABASE \"{name}\" SET timezone = 'Asia/Kolkata'"))
    engine = open_engine(settings.database_url(name))
    try:
        migrate(engine)
        yield engine
    finally:
        engine.dispose()
        with admin.connect() as connection:
            connection.execute(text(f'DROP DATABASE "{name}"'))
        admin.dispose()


@pytest.fixture
def db(database: Engine, settings: Settings) -> Engine:
    """An empty database with the invented people, requests, and policies."""
    names = ", ".join(table.name for table in Base.metadata.sorted_tables)
    with database.begin() as connection:
        connection.execute(text(f"TRUNCATE {names}"))
    seed(database, settings.sample_data)
    return database


@pytest.fixture
def evidence(db: Engine) -> EvidenceService:
    return EvidenceService(db, SOURCE_NAME)


@pytest.fixture
def stocked(db: Engine, settings: Settings) -> Engine:
    """The database after one complete import."""
    sync(db, build_source(settings.sample_data))
    return db


@pytest.fixture
def packets(stocked: Engine, evidence: EvidenceService) -> PacketService:
    return PacketService(stocked, evidence, MockProvider())


@pytest.fixture
def follow_ups(
    stocked: Engine, evidence: EvidenceService, packets: PacketService
) -> FollowUpService:
    return FollowUpService(stocked, evidence, packets)
