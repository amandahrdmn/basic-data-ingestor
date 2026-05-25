from collections.abc import Generator

import pytest
from sqlalchemy.orm import Session


@pytest.fixture
def db() -> Generator[Session, None, None]:
    """Provide a test DB session with per-test transactional isolation.

    Creates a nested transaction (connection.begin() + SQLAlchemy savepoint mode)
    so that Session.commit() flushes to the test transaction without affecting the
    outer managed test DB. Teardown rolls back all test writes automatically,
    ensuring each test is isolated and doesn't leak data to others.

    Yields:
        A SQLAlchemy Session bound to the test database connection.
    """
    from app.db import session as db_session

    engine = db_session.get_engine()
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(
        bind=connection,
        autoflush=False,
        expire_on_commit=False,
        # SQLAlchemy 2.0 "conditional_savepoint" mode (the default): because the
        # connection already has an active transaction, the session joins it
        # directly. session.commit() flushes to the connection's transaction
        # buffer without committing the underlying connection-level transaction.
        # The outer transaction is rolled back at teardown, undoing all test
        # writes and keeping each test isolated.
    )

    try:
        yield session
    finally:
        session.close()
        if transaction.is_active:
            transaction.rollback()
        connection.close()
