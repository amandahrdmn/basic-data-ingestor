from collections.abc import Generator
from contextlib import contextmanager

from sqlalchemy.orm import Session


@contextmanager
def _rollback_on_error(db_session: Session) -> Generator[None, None, None]:
    """Context manager that rolls back the database session if an exception occurs
    within the context."""
    try:
        yield
    except Exception:
        db_session.rollback()
        raise
