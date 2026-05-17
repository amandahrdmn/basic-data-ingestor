import json

from fastapi.testclient import TestClient

from tests.api.create.helpers import (
    assert_validation_error_envelope,
    build_temperature_payload,
    post_temperature,
)


def test_create_temperature_rejects_unknown_unit(client: TestClient) -> None:
    payload = build_temperature_payload(
        sensor_name="lab-probe-3",
        value=12.5,
        unit="X",
        recorded_at=None,
    )

    response = post_temperature(client, payload=payload)

    assert response.status_code == 422

    body = response.json()
    assert_validation_error_envelope(body)

    assert len(body["detail"]) == 1
    assert body["detail"][0]["input"] == payload["unit"]
    assert body["detail"][0]["loc"] == ["body", "unit"]
    assert body["detail"][0]["type"] == "enum"


def test_create_temperature_rejects_empty_sensor_name(client: TestClient) -> None:
    payload = build_temperature_payload(
        sensor_name="",
        value=12.5,
        unit="C",
        recorded_at=None,
    )

    response = post_temperature(client, payload=payload)

    assert response.status_code == 422

    body = response.json()
    assert_validation_error_envelope(body)

    assert len(body["detail"]) == 1
    assert body["detail"][0]["input"] == payload["sensor_name"]
    assert body["detail"][0]["loc"] == ["body", "sensor_name"]
    assert body["detail"][0]["type"] == "string_too_short"


def test_create_temperature_rejects_whitespace_sensor_name(client: TestClient) -> None:
    payload = build_temperature_payload(
        sensor_name="   ",
        value=12.5,
        unit="C",
        recorded_at=None,
    )

    response = post_temperature(client, payload=payload)

    assert response.status_code == 422

    body = response.json()
    assert_validation_error_envelope(body)

    assert len(body["detail"]) == 1
    assert body["detail"][0]["input"] == payload["sensor_name"]
    assert body["detail"][0]["loc"] == ["body", "sensor_name"]
    assert body["detail"][0]["type"] == "string_too_short"


def test_create_temperature_rejects_sensor_name_over_max_length(
    client: TestClient,
) -> None:
    payload = build_temperature_payload(
        sensor_name="a" * 129,
        value=12.5,
        unit="K",
        recorded_at=None,
    )

    response = post_temperature(client, payload=payload)

    assert response.status_code == 422

    body = response.json()
    assert_validation_error_envelope(body)

    assert len(body["detail"]) == 1
    assert body["detail"][0]["input"] == payload["sensor_name"]
    assert body["detail"][0]["loc"] == ["body", "sensor_name"]
    assert body["detail"][0]["type"] == "string_too_long"


def test_create_temperature_rejects_non_numeric_value(client: TestClient) -> None:
    payload = build_temperature_payload(
        sensor_name="lab-probe-4",
        value="12.5",
        unit="C",
        recorded_at=None,
    )

    response = post_temperature(client, payload=payload)

    assert response.status_code == 422

    body = response.json()
    assert_validation_error_envelope(body)

    assert len(body["detail"]) == 2
    assert body["detail"][0]["input"] == payload["value"]
    assert body["detail"][0]["loc"] == ["body", "value", "int"]
    assert body["detail"][0]["type"] == "int_type"
    assert body["detail"][1]["loc"] == ["body", "value", "float"]
    assert body["detail"][1]["type"] == "float_type"


def test_create_temperature_returns_422_for_nan_value(client: TestClient) -> None:
    raw_body = json.dumps(
        {
            "sensor_name": "lab-probe-7",
            "value": "NaN",
            "unit": "C",
        }
    )

    response = post_temperature(
        client,
        content=raw_body,
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422

    body = response.json()
    assert_validation_error_envelope(body)


def test_create_temperature_returns_422_for_infinite_value(client: TestClient) -> None:
    raw_body = json.dumps(
        {
            "sensor_name": "lab-probe-8",
            "value": "Infinity",
            "unit": "C",
        }
    )

    response = post_temperature(
        client,
        content=raw_body,
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422

    body = response.json()
    assert_validation_error_envelope(body)


def test_create_temperature_returns_422_for_naive_recorded_at(
    client: TestClient,
) -> None:
    payload = build_temperature_payload(
        sensor_name="lab-probe-5",
        value=18.7,
        unit="C",
        recorded_at="2026-03-15T12:00:00",
    )

    response = post_temperature(client, payload=payload)

    assert response.status_code == 422

    body = response.json()
    assert_validation_error_envelope(body)

    assert len(body["detail"]) == 1
    assert body["detail"][0]["input"] == payload["recorded_at"]
    assert body["detail"][0]["loc"] == ["body", "recorded_at"]
    assert body["detail"][0]["type"] == "timezone_aware"


def test_validation_error_detail_excludes_url_key(client: TestClient) -> None:
    payload = build_temperature_payload(
        sensor_name="lab-probe-6",
        value=22.3,
        unit="C",
        recorded_at="2026-03-15T12:00:00Z",
    )
    payload["extra_field"] = "unexpected"

    response = post_temperature(client, payload=payload)

    assert response.status_code == 422

    body = response.json()
    assert_validation_error_envelope(body)

    assert len(body["detail"]) == 1
    assert body["detail"][0]["input"] == payload["extra_field"]
    assert body["detail"][0]["loc"] == ["body", "extra_field"]
    assert body["detail"][0]["type"] == "extra_forbidden"
