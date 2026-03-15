from datetime import datetime

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_read_root() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"Hello": "World"}


def test_read_item() -> None:
    response = client.get("/items/42?q=test")
    assert response.status_code == 200
    assert response.json() == {"item_id": 42, "q": "test"}


def test_read_item_no_query() -> None:
    response = client.get("/items/1")
    assert response.status_code == 200
    assert response.json() == {"item_id": 1, "q": None}


def test_create_temperature_valid_payload() -> None:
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


def test_create_temperature_defaults_recorded_at() -> None:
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


def test_create_temperature_rejects_unknown_unit() -> None:
    payload = {
        "sensor_name": "lab-probe-3",
        "value": 12.5,
        "unit": "X",
    }

    response = client.post("/temperature", json=payload)

    assert response.status_code == 422


def test_create_temperature_rejects_sensor_name_over_max_length() -> None:
    payload = {
        "sensor_name": "a" * 129,
        "value": 12.5,
        "unit": "K",
    }

    response = client.post("/temperature", json=payload)

    assert response.status_code == 422


def test_create_temperature_rejects_non_numeric_value() -> None:
    payload = {
        "sensor_name": "lab-probe-4",
        "value": "12.5",
        "unit": "C",
    }

    response = client.post("/temperature", json=payload)

    assert response.status_code == 422


def test_create_temperature_rejects_naive_recorded_at() -> None:
    payload = {
        "sensor_name": "lab-probe-5",
        "value": 18.7,
        "unit": "C",
        "recorded_at": "2026-03-15T12:00:00",
    }

    response = client.post("/temperature", json=payload)

    assert response.status_code == 422


def test_docs_endpoint_is_available() -> None:
    response = client.get("/docs")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_openapi_schema_includes_temperature_create_route() -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    assert "/temperature" in schema["paths"]
    post_operation = schema["paths"]["/temperature"]["post"]
    assert "201" in post_operation["responses"]
    assert "422" in post_operation["responses"]
