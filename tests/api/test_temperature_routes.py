from datetime import datetime

from fastapi.testclient import TestClient

from app.schemas import TemperatureReadResponse, TemperatureUnit


def test_create_temperature_valid_payload(client: TestClient) -> None:
    payload = {
        "sensor_name": "lab-probe-1",
        "value": 25.3,
        "unit": "C",
        "recorded_at": "2026-03-15T12:00:00+00:00",
    }

    response = client.post("/temperature", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["sensor_name"] == payload["sensor_name"]
    assert body["value"] == payload["value"]
    assert body["unit"] == payload["unit"]
    recorded_at = body["recorded_at"]
    assert isinstance(recorded_at, str)
    returned_dt = datetime.fromisoformat(recorded_at.replace("Z", "+00:00"))
    expected_recorded_at = payload["recorded_at"]
    assert isinstance(expected_recorded_at, str)
    expected_dt = datetime.fromisoformat(expected_recorded_at)
    assert returned_dt == expected_dt


def test_create_temperature_defaults_recorded_at(client: TestClient) -> None:
    payload = {
        "sensor_name": "lab-probe-2",
        "value": 30,
        "unit": "F",
    }

    response = client.post("/temperature", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["sensor_name"] == "lab-probe-2"
    assert body["value"] == 30
    assert body["unit"] == "F"
    assert "recorded_at" in body
    recorded_at = body["recorded_at"]
    assert isinstance(recorded_at, str)
    parsed_dt = datetime.fromisoformat(recorded_at.replace("Z", "+00:00"))
    assert parsed_dt.tzinfo is not None


def test_create_temperature_rejects_unknown_unit(client: TestClient) -> None:
    payload = {
        "sensor_name": "lab-probe-3",
        "value": 12.5,
        "unit": "X",
    }

    response = client.post("/temperature", json=payload)

    assert response.status_code == 422


def test_create_temperature_rejects_sensor_name_over_max_length(
    client: TestClient,
) -> None:
    payload = {
        "sensor_name": "a" * 129,
        "value": 12.5,
        "unit": "K",
    }

    response = client.post("/temperature", json=payload)

    assert response.status_code == 422


def test_create_temperature_rejects_non_numeric_value(client: TestClient) -> None:
    payload = {
        "sensor_name": "lab-probe-4",
        "value": "12.5",
        "unit": "C",
    }

    response = client.post("/temperature", json=payload)

    assert response.status_code == 422


def test_create_temperature_rejects_naive_recorded_at(client: TestClient) -> None:
    payload = {
        "sensor_name": "lab-probe-5",
        "value": 18.7,
        "unit": "C",
        "recorded_at": "2026-03-15T12:00:00",
    }

    response = client.post("/temperature", json=payload)

    assert response.status_code == 422


def test_read_temperature_returns_all_existing_records(client: TestClient) -> None:
    # Route currently returns hardcoded data; this test locks the response contract.

    response = client.get("/temperature")
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, list)
    assert len(body) == 2

    records = [TemperatureReadResponse.model_validate(item) for item in body]

    record1 = records[0]
    assert record1.sensor_name == "lab-probe-1"
    assert record1.id == 1
    assert record1.value == 36.5
    assert isinstance(record1.unit, TemperatureUnit)
    assert record1.unit == TemperatureUnit.C
    assert record1.recorded_at.tzinfo is not None
    assert record1.recorded_at.isoformat() == "2024-06-01T12:00:00+08:00"

    record2 = records[1]
    assert record2.sensor_name == "lab-probe-2"
    assert record2.id == 2
    assert record2.value == 98.6
    assert isinstance(record2.unit, TemperatureUnit)
    assert record2.unit == TemperatureUnit.F
    assert record2.recorded_at.tzinfo is not None
    assert record2.recorded_at.isoformat() == "2024-06-01T12:05:00+00:00"
