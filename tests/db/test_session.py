import os
from collections.abc import Generator
from datetime import datetime, timezone
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from app import settings as settings_module
from app.db import session as db_session
from app.db.models import Temperature


class DummySession:
    def __init__(self) -> None:
        self.close_calls = 0

    def close(self) -> None:
        self.close_calls += 1


@pytest.fixture
def rollback_regression_probe() -> Generator[dict[str, int | None], None, None]:
    state: dict[str, int | None] = {"record_id": None}
    yield state

    record_id = state["record_id"]
    assert record_id is not None

    with db_session.get_engine().connect() as connection:
        verification_session = Session(connection)
        try:
            assert verification_session.get(Temperature, record_id) is None
        finally:
            verification_session.close()


def test_get_db_yields_session_and_closes_on_generator_close(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    dummy = DummySession()
    monkeypatch.setattr(db_session, "SessionLocal", lambda: dummy)

    generator = db_session.get_db()
    yielded = next(generator)

    assert yielded is dummy
    assert dummy.close_calls == 0

    generator.close()

    assert dummy.close_calls == 1


def test_get_db_closes_session_when_generator_raises(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    dummy = DummySession()
    monkeypatch.setattr(db_session, "SessionLocal", lambda: dummy)

    generator = db_session.get_db()
    _ = next(generator)

    with pytest.raises(RuntimeError):
        generator.throw(RuntimeError("boom"))

    assert dummy.close_calls == 1


def test_always_uses_test_db_not_production_db():
    db_session.reset_db_runtime()

    configured_env_file = os.environ.get(settings_module.ENV_FILE_VARIABLE)
    assert configured_env_file is not None

    resolved_env_file = Path(configured_env_file).resolve()
    assert resolved_env_file != settings_module.DEFAULT_ENV_FILE.resolve(), (
        "Tests must not use the default app env file (.env); "
        "configure APP_ENV_FILE for the test environment."
    )

    url = db_session.get_database_url()
    engine_url = str(db_session.engine.url)

    assert url != settings_module.DEFAULT_DATABASE_URL, (
        "Tests must not use the default production database URL; "
        "set DATABASE_URL in the test env file."
    )

    assert engine_url == url


def test_reset_db_runtime_rebuilds_engine_from_current_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_engine = db_session.engine
    original_get_database_url = db_session.get_database_url
    switched_url = "sqlite:///./tmp_reset_runtime.sqlite3"

    monkeypatch.setattr(db_session, "get_database_url", lambda: switched_url)
    db_session.reset_db_runtime()

    assert str(db_session.engine.url) == switched_url
    assert db_session.engine is not original_engine

    monkeypatch.setattr(db_session, "get_database_url", original_get_database_url)
    db_session.reset_db_runtime()


def test_db_fixture_commits_visible_within_test(
    rollback_regression_probe: dict[str, int | None],
    db: Session,
) -> None:
    reading = Temperature(
        sensor_name="rollback-regression-sensor",
        value=25,
        multiplier=1,
        unit="C",
        recorded_at=datetime(2026, 5, 18, 12, 0, 0, tzinfo=timezone.utc),
    )

    db.add(reading)
    db.commit()
    db.refresh(reading)

    rollback_regression_probe["record_id"] = reading.id

    assert reading.id is not None
    assert db.get(Temperature, reading.id) is not None


def test_get_db_closes_session_on_early_exception(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify get_db closes the session even if an exception is raised in the route.

    This tests the critical cleanup path: if a route handler raises an exception
    before or after committing, the finally block in get_db must still close the
    session to avoid resource leaks.
    """
    dummy = DummySession()
    monkeypatch.setattr(db_session, "SessionLocal", lambda: dummy)

    generator = db_session.get_db()
    next(generator)

    assert dummy.close_calls == 0

    # Simulate a route handler raising an exception
    with pytest.raises(ValueError):
        try:
            raise ValueError("simulated route error")
        finally:
            # What the route's finally or FastAPI's exception handling would do
            generator.close()

    assert dummy.close_calls == 1


def test_get_db_closes_on_explicit_break(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify get_db closes the session if the generator is not fully consumed.

    A poorly written route could break out of or not fully consume the generator.
    The finally block must still clean up.
    """
    dummy = DummySession()
    monkeypatch.setattr(db_session, "SessionLocal", lambda: dummy)

    generator = db_session.get_db()
    next(generator)

    # Simulate early exit (e.g., via return in a route)
    generator.close()

    assert dummy.close_calls == 1
