from fastapi import HTTPException
from fastapi.testclient import TestClient
from pytest_mock import MockerFixture

from app.errors.http_status_map import CLIENT_ERROR_FALLBACK, HTTP_STATUS_MAP
from app.errors.messages import BASIC_EXCEPTION_MESSAGE


def _assert_error_response_ref(response_entry: dict) -> None:
    schema = response_entry["content"]["application/json"]["schema"]
    assert schema["$ref"] == "#/components/schemas/ErrorResponse"


def _assert_runtime_body_matches_error_schema(
    response_body: dict,
    error_schema: dict,
) -> None:
    properties = error_schema["properties"]
    required = set(error_schema.get("required", []))

    assert required.issubset(response_body.keys())
    assert set(response_body.keys()).issubset(properties.keys())
    assert isinstance(response_body["error"], str)
    assert isinstance(response_body["status_code"], int)


def test_docs_endpoint_is_available(client: TestClient) -> None:
    response = client.get("/docs")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_openapi_schema_includes_temperature_create_route(client: TestClient) -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    assert "/temperature" in schema["paths"]
    post_operation = schema["paths"]["/temperature"]["post"]
    assert "201" in post_operation["responses"]
    assert "400" in post_operation["responses"]
    assert "401" in post_operation["responses"]
    assert "403" in post_operation["responses"]
    assert "404" in post_operation["responses"]
    assert "500" in post_operation["responses"]
    assert "422" in post_operation["responses"]
    assert (
        post_operation["responses"]["400"]["description"]
        == CLIENT_ERROR_FALLBACK.detail
    )
    assert (
        post_operation["responses"]["401"]["description"] == HTTP_STATUS_MAP[401].detail
    )
    assert (
        post_operation["responses"]["403"]["description"] == HTTP_STATUS_MAP[403].detail
    )
    assert (
        post_operation["responses"]["404"]["description"] == HTTP_STATUS_MAP[404].detail
    )
    assert post_operation["responses"]["500"]["description"] == BASIC_EXCEPTION_MESSAGE

    _assert_error_response_ref(post_operation["responses"]["400"])
    _assert_error_response_ref(post_operation["responses"]["401"])
    _assert_error_response_ref(post_operation["responses"]["403"])
    _assert_error_response_ref(post_operation["responses"]["404"])
    _assert_error_response_ref(post_operation["responses"]["422"])
    _assert_error_response_ref(post_operation["responses"]["500"])

    payload_schema = post_operation["requestBody"]["content"]["application/json"][
        "schema"
    ]
    expected_ref = "#/components/schemas/TemperatureCreateRequest"
    assert payload_schema["$ref"] == expected_ref
    response_schema = post_operation["responses"]["201"]["content"]["application/json"][
        "schema"
    ]
    expected_ref = "#/components/schemas/TemperatureReadResponse"
    assert response_schema["$ref"] == expected_ref


def test_openapi_schema_create_route_schema_has_expected_properties(
    client: TestClient,
) -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    post_operation = schema["paths"]["/temperature"]["post"]
    payload_schema = post_operation["requestBody"]["content"]["application/json"][
        "schema"
    ]
    assert payload_schema["$ref"] == "#/components/schemas/TemperatureCreateRequest"
    components = schema["components"]["schemas"]
    create_request_schema = components["TemperatureCreateRequest"]
    properties = create_request_schema["properties"]

    assert "sensor_name" in properties
    assert "value" in properties
    assert "unit" in properties
    assert "recorded_at" in properties
    assert properties["sensor_name"]["type"] == "string"
    assert properties["value"]["anyOf"][0]["type"] in ("number", "integer")
    assert properties["value"]["anyOf"][1]["type"] in ("number", "integer")
    assert properties["unit"]["$ref"] == "#/components/schemas/TemperatureUnit"
    assert properties["recorded_at"]["type"] == "string"
    assert properties["recorded_at"]["format"] == "date-time"


def test_openapi_schema_includes_temperature_read_route(client: TestClient) -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    assert "/temperature" in schema["paths"]
    get_operation = schema["paths"]["/temperature"]["get"]
    assert "200" in get_operation["responses"]
    response_schema = get_operation["responses"]["200"]["content"]["application/json"][
        "schema"
    ]
    assert response_schema["type"] == "array"
    expected_ref = "#/components/schemas/TemperatureReadResponse"
    assert response_schema["items"]["$ref"] == expected_ref


def test_openapi_schema_read_route_schema_has_expected_properties(
    client: TestClient,
) -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    get_operation = schema["paths"]["/temperature"]["get"]
    response_schema = get_operation["responses"]["200"]["content"]["application/json"][
        "schema"
    ]
    assert response_schema["type"] == "array"
    expected_ref = "#/components/schemas/TemperatureReadResponse"
    assert response_schema["items"]["$ref"] == expected_ref
    components = schema["components"]["schemas"]
    read_response_schema = components["TemperatureReadResponse"]
    properties = read_response_schema["properties"]

    assert "id" in properties
    assert "sensor_name" in properties
    assert "value" in properties
    assert "unit" in properties
    assert "recorded_at" in properties
    assert properties["id"]["type"] == "integer"
    assert properties["sensor_name"]["type"] == "string"
    assert properties["sensor_name"]["minLength"] == 1
    assert properties["sensor_name"]["maxLength"] == 128
    assert properties["value"]["type"] == "string"
    assert properties["unit"]["$ref"] == "#/components/schemas/TemperatureUnit"
    assert properties["recorded_at"]["type"] == "string"
    assert properties["recorded_at"]["format"] == "date-time"


def test_openapi_error_schema_matches_runtime_error_envelopes(
    client: TestClient,
    error_client: TestClient,
    mocker: MockerFixture,
) -> None:
    openapi = client.get("/openapi.json").json()
    post_operation = openapi["paths"]["/temperature"]["post"]
    response_400_schema = post_operation["responses"]["400"]["content"][
        "application/json"
    ]["schema"]
    assert response_400_schema["$ref"] == "#/components/schemas/ErrorResponse"

    error_schema = openapi["components"]["schemas"]["ErrorResponse"]

    # 422: validation error envelope
    response_422 = client.post(
        "/temperature",
        json={
            "sensor_name": "lab-probe-1",
            "value": 25.3,
            "unit": "X",
        },
    )
    assert response_422.status_code == 422
    _assert_runtime_body_matches_error_schema(response_422.json(), error_schema)

    # 400: HTTPException(409) is normalized by policy to 400.
    mocker.patch(
        "app.api.routes.store_temperature",
        side_effect=HTTPException(status_code=409, detail="duplicate key"),
    )
    response_400 = error_client.post(
        "/temperature",
        json={
            "sensor_name": "lab-probe-2",
            "value": 30,
            "unit": "F",
        },
    )
    assert response_400.status_code == 400
    _assert_runtime_body_matches_error_schema(response_400.json(), error_schema)

    # 500: unexpected exception envelope.
    mocker.patch(
        "app.api.routes.store_temperature",
        side_effect=Exception("db down"),
    )
    response_500 = error_client.post(
        "/temperature",
        json={
            "sensor_name": "lab-probe-3",
            "value": 22,
            "unit": "C",
        },
    )
    assert response_500.status_code == 500
    _assert_runtime_body_matches_error_schema(response_500.json(), error_schema)
