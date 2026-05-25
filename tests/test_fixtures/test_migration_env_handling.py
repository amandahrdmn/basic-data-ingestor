import os
from unittest.mock import patch

import pytest


def test_migration_helper_restores_database_url_on_failure() -> None:
    from tests.fixtures.migrations import run_migrations

    original_url = "sqlite:///./original_test.sqlite3"
    temp_url = "sqlite:///./temp_migration.sqlite3"

    with patch.dict("os.environ", {"DATABASE_URL": original_url}):
        assert os.environ["DATABASE_URL"] == original_url

        with patch(
            "alembic.command.upgrade",
            side_effect=RuntimeError("Mock migration failure"),
        ):
            with pytest.raises(RuntimeError, match="Mock migration failure"):
                run_migrations(temp_url)

        assert os.environ["DATABASE_URL"] == original_url


def test_migration_helper_restores_database_url_unset_on_failure() -> None:
    from tests.fixtures.migrations import run_migrations

    temp_url = "sqlite:///./temp_migration.sqlite3"

    os.environ.pop("DATABASE_URL", None)
    assert "DATABASE_URL" not in os.environ

    with patch(
        "alembic.command.upgrade",
        side_effect=RuntimeError("Mock migration failure"),
    ):
        with pytest.raises(RuntimeError, match="Mock migration failure"):
            run_migrations(temp_url)

    assert "DATABASE_URL" not in os.environ


def test_migration_helper_restores_database_url_on_success() -> None:
    from tests.fixtures.migrations import run_migrations

    original_url = "sqlite:///./original_test.sqlite3"

    with patch.dict("os.environ", {"DATABASE_URL": original_url}):
        with patch("alembic.command.upgrade"):
            run_migrations("sqlite:///./temp_migration.sqlite3")

        assert os.environ["DATABASE_URL"] == original_url
