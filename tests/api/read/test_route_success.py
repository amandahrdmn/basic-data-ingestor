from fastapi.testclient import TestClient

from app.schemas import TemperatureReadResponse, TemperatureUnit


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
    assert float(record1.value) == 36.5
    assert isinstance(record1.unit, TemperatureUnit)
    assert record1.unit == TemperatureUnit.C
    assert record1.recorded_at.tzinfo is not None
    assert record1.recorded_at.isoformat() == "2024-06-01T12:00:00+08:00"

    record2 = records[1]
    assert record2.sensor_name == "lab-probe-2"
    assert record2.id == 2
    assert float(record2.value) == 98.6
    assert isinstance(record2.unit, TemperatureUnit)
    assert record2.unit == TemperatureUnit.F
    assert record2.recorded_at.tzinfo is not None
    assert record2.recorded_at.isoformat() == "2024-06-01T12:05:00+00:00"
