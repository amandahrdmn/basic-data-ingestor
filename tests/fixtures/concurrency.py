from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from tests.fixtures.http_client import _get_db_override_context
from tests.fixtures.migrations import run_migrations


@pytest.fixture
def isolated_concurrency_app(
    tmp_path: Path,
) -> Generator[tuple[FastAPI, sessionmaker[Session]], None, None]:
    """Provide an isolated FastAPI app with its own test database.

    Used to validate that the main test app and fixture isolation mechanisms
    don't allow data to leak between separate application instances. The app
    is wired to a temporary SQLite database, allowing concurrent writes to verify
    transaction isolation without affecting the main test DB.

    Args:
        tmp_path: pytest's temporary directory fixture.

    Yields:
        Tuple of (FastAPI app instance, sessionmaker for the isolated DB).
        The sessionmaker allows tests to directly query the isolated database
        to verify that records created via the main app fixture did not leak.
    """
    from app.main import create_app

    isolated_db_path = tmp_path / "concurrency.sqlite3"
    isolated_database_url = f"sqlite:///{isolated_db_path.as_posix()}"

    run_migrations(isolated_database_url)

    engine = create_engine(
        isolated_database_url,
        connect_args={"check_same_thread": False},
    )
    session_factory = sessionmaker(
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
        bind=engine,
    )

    app = create_app()

    def override_get_db() -> Generator[Session, None, None]:
        session = session_factory()
        try:
            yield session
        finally:
            session.close()

    try:
        with _get_db_override_context(app, override_get_db):
            yield app, session_factory
    finally:
        engine.dispose()
        if isolated_db_path.exists():
            isolated_db_path.unlink()
