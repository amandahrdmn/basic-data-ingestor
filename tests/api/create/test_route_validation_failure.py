import json
from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.api.create.helpers import (
    assert_validation_error_envelope,
    build_temperature_payload,
    post_temperature,
)


def _assert_single_detail_error(
    body: dict[str, Any],
    *,
    expected_input: Any,
    expected_loc: list[str],
    expected_type: str,
) -> None:
    assert len(body["detail"]) == 1
    assert body["detail"][0]["input"] == expected_input
    assert body["detail"][0]["loc"] == expected_loc
    assert body["detail"][0]["type"] == expected_type


@pytest.mark.parametrize(
    (
        "payload_kwargs",
        "expected_input_key",
        "expected_loc",
        "expected_type",
    ),
    [
        pytest.param(
            {
                "sensor_name": "lab-probe-3",
                "value": 12.5,
                "unit": "X",
                "recorded_at": None,
            },
            "unit",
            ["body", "unit"],
            "enum",
            id="unknown-unit",
        ),
        pytest.param(
            {
                "sensor_name": "",
                "value": 12.5,
                "unit": "C",
                "recorded_at": None,
            },
            "sensor_name",
            ["body", "sensor_name"],
            "string_too_short",
            id="empty-sensor-name",
        ),
        pytest.param(
            {
                "sensor_name": "   ",
                "value": 12.5,
                "unit": "C",
                "recorded_at": None,
            },
            "sensor_name",
            ["body", "sensor_name"],
            "string_too_short",
            id="whitespace-sensor-name",
        ),
        pytest.param(
            {
                "sensor_name": "a" * 129,
                "value": 12.5,
                "unit": "K",
                "recorded_at": None,
            },
            "sensor_name",
            ["body", "sensor_name"],
            "string_too_long",
            id="sensor-name-too-long",
        ),
        pytest.param(
            {
                "sensor_name": "lab-probe-5",
                "value": 18.7,
                "unit": "C",
                "recorded_at": "2026-03-15T12:00:00",
            },
            "recorded_at",
            ["body", "recorded_at"],
            "timezone_aware",
            id="naive-recorded-at",
        ),
        pytest.param(
            {
                "sensor_name": "lab-probe-6",
                "value": 22.3,
                "unit": "C",
                "recorded_at": "2026-03-15T12:00:00Z",
                "extra_field": "unexpected",
            },
            "extra_field",
            ["body", "extra_field"],
            "extra_forbidden",
            id="extra-forbidden",
        ),
    ],
)
def test_create_temperature_validation_single_error_cases(
    client: TestClient,
    payload_kwargs: dict[str, Any],
    expected_input_key: str,
    expected_loc: list[str],
    expected_type: str,
) -> None:
    builder_kwargs = {
        key: value
        for key, value in payload_kwargs.items()
        if key in {"sensor_name", "value", "unit", "recorded_at"}
    }
    payload = build_temperature_payload(**builder_kwargs)
    if "extra_field" in payload_kwargs:
        payload["extra_field"] = payload_kwargs["extra_field"]

    response = post_temperature(client, payload=payload)

    assert response.status_code == 422

    body = response.json()
    assert_validation_error_envelope(body)
    _assert_single_detail_error(
        body,
        expected_input=payload[expected_input_key],
        expected_loc=expected_loc,
        expected_type=expected_type,
    )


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


@pytest.mark.parametrize(
    "raw_value",
    [
        pytest.param("NaN", id="nan"),
        pytest.param("Infinity", id="infinity"),
    ],
)
def test_create_temperature_returns_422_for_non_finite_value(
    client: TestClient,
    raw_value: str,
) -> None:
    raw_body = json.dumps(
        {
            "sensor_name": "lab-probe-8",
            "value": raw_value,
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
