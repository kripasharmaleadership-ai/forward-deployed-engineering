import subprocess
import sys

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import Engine, inspect, text
from sqlalchemy.exc import IntegrityError

from asteria.adapters.synthetic import build_source
from asteria.cli import main
from asteria.config import Settings
from asteria.errors import ConfigurationError
from asteria.services.refusals import record_refusal
from asteria.services.seed import seed
from asteria.services.sync import sync
from asteria.storage.database import alembic_config, migrate, reset
from asteria.storage.tables import Base


def test_migrations_match_the_tables_and_can_be_undone(db: Engine) -> None:
    with db.begin() as connection:
        assert compare_metadata(MigrationContext.configure(connection), Base.metadata) == []
        command.downgrade(alembic_config(connection), "base")
        assert inspect(connection).get_table_names() == ["alembic_version"]
    migrate(db)


def test_an_upgrade_keeps_old_history_and_does_not_guess(db: Engine) -> None:
    with db.begin() as connection:
        command.downgrade(alembic_config(connection), "0003")
        connection.execute(
            text(
                "INSERT INTO audit_events (request_id, team_id, actor_id, event_type, result, "
                "trace_id, created_at) VALUES ('REQ-103', 'team-a', 'nina', "
                "'FOLLOW_UP_RECORDED', 'SUCCEEDED', 'old', now())"
            )
        )
    migrate(db)
    with db.connect() as connection:
        rows = connection.execute(
            text("SELECT trace_id, follow_up_id, follow_up_version FROM audit_events")
        ).all()
    assert [tuple(row) for row in rows] == [("old", None, None)]


def test_loading_the_sample_data_twice_adds_nothing(db: Engine, settings: Settings) -> None:
    assert set(seed(db, settings.sample_data).values()) == {0}


@pytest.mark.parametrize(
    "statement",
    [
        "INSERT INTO requests VALUES ('X', 't', 'T', now(), NULL, 'CONFIRMED')",
        "INSERT INTO requests VALUES ('X', 't', 'T', now(), '2026-01-01', 'UNKNOWN')",
        "INSERT INTO requests VALUES ('X', 't', 'T', now(), NULL, 'MAYBE')",
        "INSERT INTO principals VALUES ('X', 'admin', '{}')",
        "INSERT INTO policy_versions VALUES ('X', 1, 'T', '2026-01-01', '2026-01-01')",
        "INSERT INTO passages VALUES ('s', 'NOT-THERE', 1, 'p1', 1, 'text')",
    ],
)
def test_the_database_also_refuses_bad_rows(db: Engine, statement: str) -> None:
    with pytest.raises(IntegrityError), db.begin() as connection:
        connection.execute(text(statement))


def test_reset_needs_the_database_name(db: Engine, settings: Settings) -> None:
    sync(db, build_source(settings.sample_data))
    for wrong in (None, "", "postgres"):
        with pytest.raises(ConfigurationError):
            reset(db, settings, wrong)
    with db.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM source_versions")) == 20
    reset(db, settings, settings.db_name)
    with db.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM source_versions")) == 0


@pytest.fixture
def commands(database: Engine, monkeypatch: pytest.MonkeyPatch) -> None:
    """Point the commands at the temporary test database."""
    monkeypatch.setenv("ASTERIA_DB_NAME", str(database.url.database))


def test_reader_commands(db: Engine, commands: None, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["setup"]) == 0
    assert main(["sync"]) == 0
    assert "Added: 20" in capsys.readouterr().out

    assert main(["evidence", "REQ-103", "--as", "nina"]) == 0
    output = capsys.readouterr().out
    assert "PARTIAL" in output
    assert "REC-302 v1: It belongs to REQ-118" in output
    assert "REC-501 v2: It has CASE-7731" in output

    assert main(["passage", "REC-402", "1", "p2", "--request", "REQ-104", "--as", "nina"]) == 0
    assert "18 December 2025" in capsys.readouterr().out

    assert main(["evidence", "REQ-201", "--as", "nina"]) == 1
    assert "NOT_FOUND" in capsys.readouterr().err


def test_sec06_the_refusals_command_shows_the_newest_first(
    db: Engine, commands: None, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["refusals"]) == 0
    assert "No refused attempts" in capsys.readouterr().out
    record_refusal(db, "analyst-b", "GET /packets/{packet_id}", "NOT_FOUND")
    record_refusal(db, "reviewer-a", "POST /packets/{packet_id}/submit", "FORBIDDEN_ACTION")
    assert main(["refusals", "--limit", "1"]) == 0
    output = capsys.readouterr().out
    assert "reviewer-a" in output
    assert "analyst-b" not in output


def test_commands_before_setup_say_what_to_do(
    db: Engine, commands: None, capsys: pytest.CaptureFixture[str]
) -> None:
    with db.begin() as connection:
        command.downgrade(alembic_config(connection), "base")
    assert main(["sync"]) == 1
    assert "asteria setup" in capsys.readouterr().err
    migrate(db)


def test_wrong_connection_details_do_not_show_the_password(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("ASTERIA_DB_PASSWORD", "wrong-password-value")
    assert main(["sync"]) == 1
    error = capsys.readouterr().err
    assert "Could not connect" in error
    assert "wrong-password-value" not in error


def test_help_works_as_a_module() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "asteria.cli", "--help"], capture_output=True, text=True, check=True
    )
    assert "synthetic" in result.stdout
