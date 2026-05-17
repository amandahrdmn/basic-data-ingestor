import os
from pathlib import Path

import pytest

from app import settings as settings_module
from app.db import session as db_session


class DummySession:
    def __init__(self) -> None:
        self.close_calls = 0

    def close(self) -> None:
        self.close_calls += 1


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

    # Verify engine/runtime URL stay consistent.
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

    # Restore module behavior for remaining tests in this process.
    monkeypatch.setattr(db_session, "get_database_url", original_get_database_url)
    db_session.reset_db_runtime()
