from datetime import datetime

from sqlalchemy.orm import Session

from app.enums.temperature import TemperatureUnit
from app.schemas import TemperatureCreateRequest, TemperatureReadResponse
from app.services.temperature import store_temperature


def test_service_accepts_valid_TemperatureCreateRequest(db: Session) -> None:
    payload = TemperatureCreateRequest(
        sensor_name="Test Sensor",
        value=23.5,
        unit=TemperatureUnit.C,
        recorded_at=datetime.fromisoformat("2026-03-15T12:00:00+00:00"),
    )

    # NOTE: we don't need to assert anything about the response here since we're
    # primarily testing that no exceptions are raised for a valid request, but
    # we can still check that the response has the expected structure and values

    response = store_temperature(payload, db)

    assert response.id is not None
    assert response.sensor_name == payload.sensor_name
    assert response.value == payload.value
    assert response.unit == payload.unit
    assert response.recorded_at == payload.recorded_at


def test_service_returns_TemperatureReadResponse_with_correct_values(
    db: Session,
) -> None:
    payload = TemperatureCreateRequest(
        sensor_name="Test Sensor",
        value=23.5,
        unit=TemperatureUnit.C,
        recorded_at=datetime.fromisoformat("2026-03-15T12:00:00+00:00"),
    )

    response = store_temperature(payload, db)

    assert isinstance(response, TemperatureReadResponse)
    assert response.sensor_name == payload.sensor_name
    assert response.value == payload.value
    assert response.unit == payload.unit
    assert response.recorded_at == payload.recorded_at


def test_service_handles_decimal_conversion_correctly(db: Session) -> None:
    payload = TemperatureCreateRequest(
        sensor_name="Test Sensor",
        value=23.5678,
        unit=TemperatureUnit.C,
        recorded_at=datetime.fromisoformat("2026-03-15T12:00:00+00:00"),
    )

    response = store_temperature(payload, db)

    assert isinstance(response, TemperatureReadResponse)
    assert response.sensor_name == payload.sensor_name
    assert float(response.value) == payload.value
    assert response.unit == payload.unit
    assert response.recorded_at == payload.recorded_at
