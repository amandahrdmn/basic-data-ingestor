from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi.testclient import TestClient

TEMPERATURE_ROUTE = "/temperature"
DEFAULT_RECORDED_AT = "2026-03-15T12:00:00+00:00"


def build_temperature_payload(
    *,
    sensor_name: str = "lab-probe-1",
    value: str | float | int = 25.3,
    unit: str = "C",
    recorded_at: str | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "sensor_name": sensor_name,
        "value": value,
        "unit": unit,
    }
    if recorded_at is not None:
        payload["recorded_at"] = recorded_at
    return payload


def post_temperature(
    client: TestClient,
    *,
    payload: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    content: str | None = None,
):
    if content is not None:
        return client.post(TEMPERATURE_ROUTE, content=content, headers=headers)

    request_payload = payload if payload is not None else build_temperature_payload()
    return client.post(TEMPERATURE_ROUTE, json=request_payload, headers=headers)


def parse_api_datetime(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def assert_created_temperature_response(
    body: dict[str, Any],
    *,
    expected_payload: dict[str, Any],
) -> datetime:
    assert body["id"] is not None
    assert isinstance(body["id"], int)
    assert body["sensor_name"] == expected_payload["sensor_name"]
    assert float(str(body["value"])) == float(str(expected_payload["value"]))
    assert body["unit"] == expected_payload["unit"]

    recorded_at = body["recorded_at"]
    assert isinstance(recorded_at, str)
    parsed_datetime = parse_api_datetime(recorded_at)

    return parsed_datetime


def assert_recorded_at_is_as_expected(
    actual: datetime,
    expected: str | None,
) -> None:
    if expected is not None:
        expected_recorded_at = parse_api_datetime(expected)
    else:
        expected_recorded_at = None
    assert isinstance(actual, datetime)
    assert actual.utcoffset() == timedelta(0)

    if expected_recorded_at is not None:
        assert actual == expected_recorded_at.astimezone(timezone.utc)
        assert actual.utcoffset() == timedelta(0)
    else:
        now = datetime.now(timezone.utc)
        assert abs(actual - now) < timedelta(seconds=5)


def assert_error_response(
    body: dict[str, Any],
    *,
    error: str,
    status_code: int,
    request_id: str | None,
    detail: Any,
) -> None:
    assert body == {
        "error": error,
        "status_code": status_code,
        "detail": detail,
        "request_id": request_id,
    }


def assert_validation_error_envelope(
    body: dict[str, Any],
    *,
    request_id: str | None = None,
) -> None:
    assert body["error"] == "ValidationError"
    assert body["status_code"] == 422
    assert body["request_id"] == request_id
