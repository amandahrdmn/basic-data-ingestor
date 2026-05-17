from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.conversions.temperature import decimal_to_fixed_point
from app.db.models import Temperature
from tests.api.create.helpers import (
    assert_created_temperature_response,
    assert_recorded_at_is_as_expected,
    build_temperature_payload,
    post_temperature,
)

pytestmark = pytest.mark.usefixtures("isolate_dependency_overrides")


_test_payloads = [
    {
        "sensor_name": "lab-probe-1",
        "value": 25,
        "unit": "C",
        "recorded_at": "2026-03-15T12:00:00+00:00",
    },
    {
        "sensor_name": "a" * 128,  # max length sensor name test
        "value": 30.5,
        "unit": "C",
        "recorded_at": "2026-03-15T12:00:00+00:00",
    },
    {
        "sensor_name": "!@#$%^&*()",  # special characters in sensor name test
        "value": 25,
        "unit": "C",
        "recorded_at": "2026-03-15T12:00:00+00:00",
    },
    {
        "sensor_name": "lab-probe-2",
        "value": 77,
        "unit": "F",
        "recorded_at": "2026-03-15T12:00:00+08:00",
    },
    {
        "sensor_name": "lab-probe-3",
        "value": 22.567890123,  # high precision value
        "unit": "F",
        "recorded_at": "2026-03-15T12:00:00+00:00",
    },
    {
        "sensor_name": "lab-probe-4",
        "value": -5.2,  # negative value test
        "unit": "C",
        "recorded_at": "2026-03-15T12:00:00+00:00",
    },
    {
        "sensor_name": "lab-probe-5",
        "value": -459.67,  # extreme low value test
        "unit": "F",
        "recorded_at": "2026-03-15T12:00:00+00:00",
    },
    {
        "sensor_name": "lab-probe-6",
        "value": 0,  # absolute zero
        "unit": "K",
        "recorded_at": "2026-03-15T12:00:00+00:00",
    },
    {
        "sensor_name": "lab-probe-7",
        "value": 100000,  # extreme high value test
        "unit": "F",
        "recorded_at": "2026-03-15T12:00:00+00:00",
    },
    {
        "sensor_name": "lab-probe-8",
        "value": 18.7,
        "unit": "C",
        # No recorded_at provided, should default to current time.
    },
    {
        "sensor_name": "lab-probe-9",
        "value": 30,
        "unit": "F",
        "recorded_at": None,  # Explicitly null recorded_at to test defaulting
    },
    {
        "sensor_name": "lab-probe-10",
        "value": 15.5,
        "unit": "C",
        "recorded_at": "2026-03-15T12:00:00Z",  # UTC time with 'Z' suffix
    },
    {
        "sensor_name": "lab-probe-11",
        "value": 68,
        "unit": "F",
        "recorded_at": "2026-03-15T12:00:00-05:00",  # Time with negative offset
    },
    {
        "sensor_name": "lab-probe-12",
        "value": 20,
        "unit": "C",
        "recorded_at": "2026-03-15T12:00:00+02:00",  # Time with positive offset
    },
    {
        "sensor_name": "lab-probe-13",
        "value": 25.5,
        "unit": "C",
        "recorded_at": "2126-03-15T12:00:00+00:00",  # far future timestamp
    },
    {
        "sensor_name": "lab-probe-14",
        "value": 25.5,
        "unit": "C",
        "recorded_at": "1926-03-15T12:00:00+00:00",  # far past timestamp
    },
    {
        "sensor_name": "lab-probe-15",
        "value": 0,
        "unit": "C",
        "recorded_at": "2024-02-29T12:00:00+00:00",  # leap year date test
    },
    {
        "sensor_name": "lab-probe-16",
        "value": 100,
        "unit": "F",
        "recorded_at": "2024-11-03T01:30:00-04:00",  # DST end transition time
    },
]


@pytest.mark.parametrize(
    "payload",
    _test_payloads,
)
def test_create_temperature_valid_payload(client: TestClient, payload: dict) -> None:
    payload = build_temperature_payload(**payload)

    response = post_temperature(client, payload=payload)

    # assertions for response (returns TemperatureReadResponse)
    assert response.status_code == 201
    body = response.json()
    returned_dt = assert_created_temperature_response(body, expected_payload=payload)

    assert_recorded_at_is_as_expected(
        actual=returned_dt,
        expected=payload.get("recorded_at"),
    )


@pytest.mark.parametrize(
    "payload",
    _test_payloads,
)
def test_create_temperature_persists_in_db(
    client: TestClient,
    db: Session,
    payload: dict,
) -> None:
    payload = build_temperature_payload(**payload)

    response = post_temperature(client, payload=payload)

    assert response.status_code == 201
    body = response.json()

    # db persistence assertions
    db_temperature = db.get(Temperature, body["id"])

    expected_value, multiplier = decimal_to_fixed_point(payload["value"])

    assert db_temperature is not None
    assert db_temperature.sensor_name == payload["sensor_name"]
    assert db_temperature.value == expected_value
    assert db_temperature.multiplier == multiplier
    assert db_temperature.unit == payload["unit"]

    assert_recorded_at_is_as_expected(
        actual=db_temperature.recorded_at,
        expected=payload.get("recorded_at"),
    )


def test_create_temperature_repeated_inserts_succeeds(client: TestClient) -> None:
    responses = []
    payload = build_temperature_payload(
        value=22.5,
        recorded_at="2026-03-15T12:00:00+08:00",
    )

    for _ in range(10):
        responses.append(post_temperature(client, payload=payload))

    ids = []

    for response in responses:
        assert response.status_code == 201
        body = response.json()
        assert body["id"] is not None
        assert isinstance(body["id"], int)
        ids.append(body["id"])

    assert len(ids) == len(
        set(ids)
    ), "ID collision detected: duplicate IDs found in responses"


def test_create_temperature_concurrent_inserts_succeed_with_unique_ids(
    db: Session,
) -> None:
    from app.main import create_app

    # Use a fresh app instance for this concurrency test to avoid shared
    # singleton state between tests (e.g., dependency overrides).
    app = create_app()

    request_count = 10
    start_barrier = Barrier(request_count)

    def _post_temperature(index: int) -> tuple[int, dict, str]:
        sensor_name = f"concurrent-sensor-{index}"

        payload = build_temperature_payload(sensor_name=sensor_name, value=22.5)

        with TestClient(app) as thread_client:
            start_barrier.wait(timeout=5)
            response = post_temperature(thread_client, payload=payload)

        return response.status_code, response.json(), sensor_name

    with ThreadPoolExecutor(max_workers=request_count) as executor:
        results = list(executor.map(_post_temperature, range(request_count)))

    statuses = [status_code for status_code, _, _ in results]

    id_to_sensor = {}
    ids = []
    for status_code, body, sensor_name in results:
        assert status_code == 201
        record_id = body.get("id")
        assert isinstance(record_id, int)
        id_to_sensor[record_id] = sensor_name
        ids.append(record_id)

    ids = sorted(ids)

    assert all(status == 201 for status in statuses)
    assert len(ids) == request_count
    assert len(set(ids)) == request_count
    assert len(id_to_sensor) == request_count

    for record_id in ids:
        record = db.get(Temperature, record_id)
        assert record is not None
        assert isinstance(record, Temperature)
        assert record.sensor_name == id_to_sensor[record_id]
