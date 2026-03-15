from fastapi.testclient import TestClient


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
    assert "422" in post_operation["responses"]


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
