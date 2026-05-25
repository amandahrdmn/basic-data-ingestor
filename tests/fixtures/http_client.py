from collections.abc import Callable, Generator
from contextlib import contextmanager

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session


@contextmanager
def _get_db_override_context(
    app: FastAPI,
    override_get_db: Callable[[], Generator[Session, None, None]],
) -> Generator[None, None, None]:
    from app.db.session import get_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        yield
    finally:
        app.dependency_overrides.pop(get_db, None)


def _test_client_with_db(
    db: Session,
    *,
    raise_server_exceptions: bool = True,
) -> Generator[TestClient, None, None]:
    from app.main import app

    def override_get_db() -> Generator[Session, None, None]:
        yield db

    with _get_db_override_context(app, override_get_db):
        with TestClient(
            app, raise_server_exceptions=raise_server_exceptions
        ) as test_client:
            yield test_client


@pytest.fixture
def client(db: Session) -> Generator[TestClient, None, None]:
    """TestClient with transactional isolation via the db fixture.

    Overrides the app's get_db dependency to use the test session, which
    ensures all route-level writes are isolated per test and rolled back
    at teardown. Raises server exceptions by default so test failures are
    explicit (preferred for most tests).

    Args:
        db: The transactional test session fixture.

    Yields:
        A FastAPI TestClient bound to the test session.
    """
    yield from _test_client_with_db(db)


@pytest.fixture
def error_client(db: Session) -> Generator[TestClient, None, None]:
    """TestClient that suppresses server exceptions for error handling tests.

    Same as client but with raise_server_exceptions=False, allowing tests
    to inspect error response bodies without TestClient raising the underlying
    exception. Use this when testing exception handling paths.

    Args:
        db: The transactional test session fixture.

    Yields:
        A FastAPI TestClient bound to the test session.
    """
    yield from _test_client_with_db(db, raise_server_exceptions=False)
