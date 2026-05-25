from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.models import Temperature


@pytest.fixture
def api_rollback_probe() -> Generator[dict[str, int | None], None, None]:
    from app.db import session as db_session

    state: dict[str, int | None] = {"created_id": None}
    yield state

    created_id = state["created_id"]
    if created_id is None:
        return

    with db_session.get_engine().connect() as connection:
        probe_session = Session(connection)
        try:
            assert (
                probe_session.get(Temperature, created_id) is None
            ), "Fixture rollback failed; row created via API persisted after teardown"
        finally:
            probe_session.close()


def test_request_isolation_via_rollback(
    api_rollback_probe: dict[str, int | None],
    client: TestClient,
    db: Session,
) -> None:
    # Keep api_rollback_probe first so its teardown runs last, after db teardown.
    # This ensures the probe assertion checks post-rollback state.
    payload = {
        "sensor_name": "isolation-test-sensor",
        "value": 25.5,
        "unit": "C",
        "recorded_at": "2026-05-18T12:00:00+00:00",
    }
    response = client.post("/temperature", json=payload)
    assert response.status_code == 201
    created_id = response.json()["id"]

    assert db.get(Temperature, created_id) is not None

    api_rollback_probe["created_id"] = created_id


def test_error_client_fixture_completes_successfully(
    error_client: TestClient,
) -> None:
    response = error_client.get("/")
    assert response.status_code == 200


def test_request_recovers_after_transient_db_error(
    error_client: TestClient,
    db: Session,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_commit = db.commit
    commit_calls = {"count": 0}

    def flaky_commit() -> None:
        if commit_calls["count"] == 0:
            commit_calls["count"] += 1
            raise SQLAlchemyError("forced transient commit failure")
        original_commit()

    monkeypatch.setattr(db, "commit", flaky_commit)

    failing_payload = {
        "sensor_name": "transient-error-sensor",
        "value": 25.1,
        "unit": "C",
        "recorded_at": "2026-05-18T13:30:00+00:00",
    }
    failing_response = error_client.post("/temperature", json=failing_payload)
    assert failing_response.status_code == 500

    error_body = failing_response.json()
    assert error_body["error"] == "InternalServerError"
    assert error_body["status_code"] == 500

    leaked_failed_row = (
        db.query(Temperature)
        .filter(Temperature.sensor_name == failing_payload["sensor_name"])
        .first()
    )
    assert leaked_failed_row is None

    success_payload = {
        "sensor_name": "recovery-sensor",
        "value": 26.2,
        "unit": "C",
        "recorded_at": "2026-05-18T13:31:00+00:00",
    }
    success_response = error_client.post("/temperature", json=success_payload)
    assert success_response.status_code == 201

    success_id = success_response.json()["id"]
    persisted = db.get(Temperature, success_id)
    assert persisted is not None
    assert persisted.sensor_name == success_payload["sensor_name"]


def test_isolated_concurrency_app_does_not_share_state_with_main_test_db(
    client: TestClient, db: Session, isolated_concurrency_app
) -> None:
    payload = {
        "sensor_name": "concurrency-test-sensor",
        "value": 30.0,
        "unit": "C",
        "recorded_at": "2026-05-18T13:00:00+00:00",
    }
    response = client.post("/temperature", json=payload)
    assert response.status_code == 201
    created_id = response.json()["id"]

    assert db.get(Temperature, created_id) is not None

    _, isolated_concurrent_session_factory = isolated_concurrency_app

    with isolated_concurrent_session_factory() as verify_session:
        record = verify_session.get(Temperature, created_id)
        assert record is None


def test_concurrent_isolation_app_manages_its_own_database(
    isolated_concurrency_app,
    db: Session,
) -> None:
    """Verify isolated_concurrency_app manages a completely separate database.

    The isolated app fixture creates a temporary SQLite database that allows
    tests to verify that writes to one app instance do not appear in another.
    This is critical for testing transaction isolation and proving that our
    fixtures don't accidentally share state.
    """
    from datetime import datetime, timezone

    _, session_factory = isolated_concurrency_app

    # Write to the isolated database
    with session_factory() as isolated_session:
        isolated_temp = Temperature(
            sensor_name="isolated-app-sensor",
            value=100,
            multiplier=1,
            unit="C",
            recorded_at=datetime(2026, 5, 18, 14, 0, 0, tzinfo=timezone.utc),
        )
        isolated_session.add(isolated_temp)
        isolated_session.commit()
        isolated_session.refresh(isolated_temp)
        isolated_id = isolated_temp.id

    # Verify the record exists in the isolated database
    with session_factory() as verify_session:
        assert verify_session.get(Temperature, isolated_id) is not None

    # Verify it's NOT in the main test database (db fixture)
    # This proves the databases are truly separate
    assert db.get(Temperature, isolated_id) is None


def test_xdist_worker_database_urls_are_unique_per_worker() -> None:
    """Verify that xdist workers get unique database URLs to prevent contention.

    This test validates the bootstrap.py logic that detects PYTEST_XDIST_WORKER
    and suffixes the database URL accordingly. Parallel test runs require each
    worker to have a separate database file to avoid SQLite locking issues.
    """
    from tests.fixtures.sqlite_url import sqlite_worker_database_url

    base_url = "sqlite:///./test_readings.sqlite3"

    worker_gw0_url = sqlite_worker_database_url(base_url, "gw0")
    worker_gw1_url = sqlite_worker_database_url(base_url, "gw1")

    # Each worker should get a unique URL
    assert worker_gw0_url != worker_gw1_url
    assert worker_gw0_url != base_url
    assert worker_gw1_url != base_url

    # Both should still be SQLite URLs
    assert worker_gw0_url.startswith("sqlite")
    assert worker_gw1_url.startswith("sqlite")

    # The URLs should contain the worker ID for readability
    assert "gw0" in worker_gw0_url
    assert "gw1" in worker_gw1_url
