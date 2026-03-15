import pytest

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
