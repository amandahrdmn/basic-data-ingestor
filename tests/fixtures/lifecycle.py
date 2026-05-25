import os
import sys
from collections.abc import Generator
from contextlib import contextmanager
from functools import partial

import pytest

from tests.fixtures.bootstrap import PROJECT_ROOT
from tests.fixtures.envswap import temp_environ
from tests.fixtures.migrations import run_migrations
from tests.fixtures.sqlite_url import sqlite_path_from_url

_sqlite_path_from_url = partial(sqlite_path_from_url, project_root=PROJECT_ROOT)


@contextmanager
def managed_test_db_lifecycle(database_url: str) -> Generator[None, None, None]:
    from app.db import session as db_session

    # Resolve a filesystem path only for file-backed SQLite URLs.
    db_path = _sqlite_path_from_url(database_url)

    with temp_environ({"DATABASE_URL": database_url}):
        try:
            if db_path is not None and db_path.exists():
                db_path.unlink()

            run_migrations(database_url)
            db_session.reset_db_runtime()

            yield
        finally:
            had_primary_error = sys.exc_info()[0] is not None

            try:
                if db_path is not None and db_path.exists():
                    db_path.unlink()
            except OSError:
                if not had_primary_error:
                    raise

            try:
                db_session.reset_db_runtime()
            except Exception:
                if not had_primary_error:
                    raise


@pytest.fixture(scope="session", autouse=True)
def managed_test_db() -> Generator[None, None, None]:
    """Session-scoped fixture managing the test database lifecycle.

    Runs once before all tests in the session:
    1. Detects and deletes any stale SQLite test database file
    2. Runs all Alembic migrations to create a fresh schema
    3. Yields control to the test session
    4. Cleans up the test database file on session teardown

    Uses os.environ[DATABASE_URL] configured by bootstrap.py (auto-suffixed
    with xdist worker ID if running in parallel).

    Yields:
        Nothing; fixture provides setup/teardown behavior only.

    Raises:
        RuntimeError: If DATABASE_URL is not set during collection.
    """
    database_url = os.environ.get("DATABASE_URL")
    if database_url is None:
        raise RuntimeError(
            "DATABASE_URL must be set before managed_test_db starts. "
            "tests/fixtures/bootstrap.py should configure it during pytest collection."
        )
    with managed_test_db_lifecycle(database_url):
        yield
