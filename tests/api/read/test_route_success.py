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

    expected_records = [
        ("lab-probe-1", 1, 36.5, TemperatureUnit.C, "2024-06-01T12:00:00+08:00"),
        ("lab-probe-2", 2, 98.6, TemperatureUnit.F, "2024-06-01T12:05:00+00:00"),
    ]

    for record, expected in zip(records, expected_records, strict=True):
        sensor_name, record_id, value, unit, recorded_at_iso = expected
        assert record.sensor_name == sensor_name
        assert record.id == record_id
        assert float(record.value) == value
        assert isinstance(record.unit, TemperatureUnit)
        assert record.unit == unit
        assert record.recorded_at.tzinfo is not None
        assert record.recorded_at.isoformat() == recorded_at_iso
