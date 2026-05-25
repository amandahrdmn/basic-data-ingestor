import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import inspect

from app.db import session as db_session
from tests.fixtures.lifecycle import managed_test_db_lifecycle


def test_managed_test_db_deletes_stale_sqlite_file_at_setup(tmp_path: Path) -> None:
    stale_db_path = tmp_path / "stale.sqlite3"
    stale_db_path.write_text("stale data")
    stale_database_url = f"sqlite:///{stale_db_path.as_posix()}"

    assert (
        stale_db_path.exists()
    ), "Test setup: stale file should exist before fixture runs"

    with managed_test_db_lifecycle(stale_database_url):
        from app.db import session as db_session

        engine = db_session.get_engine()
        inspector = inspect(engine)
        tables = inspector.get_table_names()

        assert (
            stale_db_path.exists()
        ), "SQLite DB file should be recreated by migrations"
        assert (
            "temperature" in tables
        ), "Stale DB should be replaced with migrated schema"


def test_managed_test_db_creates_fresh_schema_via_migrations(tmp_path: Path) -> None:
    fresh_db_path = tmp_path / "fresh.sqlite3"
    fresh_database_url = f"sqlite:///{fresh_db_path.as_posix()}"

    with managed_test_db_lifecycle(fresh_database_url):
        from app.db import session as db_session

        engine = db_session.get_engine()
        inspector = inspect(engine)
        tables = inspector.get_table_names()

        assert "temperature" in tables, "Migrations should create the temperature table"
        assert fresh_db_path.exists(), "Fresh DB file should exist after migrations"


def test_managed_test_db_deletes_sqlite_file_at_teardown(tmp_path: Path) -> None:
    cleanup_db_path = tmp_path / "cleanup.sqlite3"
    cleanup_database_url = f"sqlite:///{cleanup_db_path.as_posix()}"

    with managed_test_db_lifecycle(cleanup_database_url):
        assert cleanup_db_path.exists(), "DB file should exist while fixture is active"

    assert (
        not cleanup_db_path.exists()
    ), "DB file should be deleted after fixture teardown"


def test_managed_test_db_restores_env_and_cleans_up_on_migration_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from tests.fixtures import lifecycle as lifecycle_fixtures

    stale_db_path = tmp_path / "migration_failure.sqlite3"
    stale_db_path.write_text("stale data")
    failure_database_url = f"sqlite:///{stale_db_path.as_posix()}"

    original_database_url = os.environ["DATABASE_URL"]
    monkeypatch.setenv("DATABASE_URL", original_database_url)

    def failing_migrations(_database_url: str) -> None:
        raise RuntimeError("forced migration failure")

    monkeypatch.setattr(lifecycle_fixtures, "run_migrations", failing_migrations)

    reset_calls = {"count": 0}

    real_reset_db_runtime = db_session.reset_db_runtime

    def fake_reset_db_runtime() -> None:
        reset_calls["count"] += 1
        real_reset_db_runtime()

    monkeypatch.setattr(db_session, "reset_db_runtime", fake_reset_db_runtime)

    with pytest.raises(RuntimeError, match="forced migration failure"):
        with managed_test_db_lifecycle(failure_database_url):
            pass

    assert os.environ.get("DATABASE_URL") == original_database_url
    assert not stale_db_path.exists()
    assert reset_calls["count"] == 1


def test_managed_test_db_restores_env_after_successful_teardown(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_url = os.environ["DATABASE_URL"]
    monkeypatch.setenv("DATABASE_URL", original_url)
    test_url = f"sqlite:///{(tmp_path / 'success.sqlite3').as_posix()}"

    with managed_test_db_lifecycle(test_url):
        assert os.environ["DATABASE_URL"] == test_url

    assert os.environ["DATABASE_URL"] == original_url


def test_managed_test_db_restores_runtime_after_temp_override(
    tmp_path: Path,
    client: TestClient,
) -> None:
    original_database_url = os.environ["DATABASE_URL"]
    temporary_database_url = (
        f"sqlite:///{(tmp_path / 'temp_override.sqlite3').as_posix()}"
    )

    with managed_test_db_lifecycle(temporary_database_url):
        assert os.environ["DATABASE_URL"] == temporary_database_url

    assert os.environ["DATABASE_URL"] == original_database_url

    response = client.get("/")
    assert response.status_code == 200
