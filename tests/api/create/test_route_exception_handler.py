from collections.abc import Generator
from typing import Any, Protocol, cast
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from pytest_mock import MockerFixture
from sqlalchemy.exc import SQLAlchemyError

from app.errors.errors import TemperatureServiceException
from tests.api.create.helpers import (
    assert_error_response,
    build_temperature_payload,
    post_temperature,
)

# isolate_dependency_overrides is applied module-wide because
# setup_exception_handler_tests injects its own get_db override directly into
# app.dependency_overrides. Without per-test isolation, that override can persist
# into subsequent tests — including the overrides set by the client/error_client
# fixtures themselves. The isolation fixture saves and restores
# app.dependency_overrides around every test in this module.
pytestmark = pytest.mark.usefixtures("isolate_dependency_overrides")


def _assert_validation_error_response(
    body: dict[str, Any],
    *,
    request_id: str | None = None,
) -> None:
    assert body["error"] == "ValidationError"
    assert body["status_code"] == 422
    assert body["request_id"] == request_id


def _assert_internal_server_error_response(
    body: dict[str, Any],
    *,
    request_id: str | None = None,
) -> None:
    assert_error_response(
        body,
        error="InternalServerError",
        status_code=500,
        detail="An unexpected error occurred. Please try again later.",
        request_id=request_id,
    )


class ExceptionSetup(Protocol):
    def __call__(
        self,
        *,
        exception_class: type[Exception] | type[HTTPException] = HTTPException,
        status_code: int = 500,
        detail: str = "An unexpected error occurred. Please try again later.",
    ) -> MagicMock: ...


@pytest.fixture
def setup_exception_handler_tests(
    mocker: MockerFixture,
) -> Generator[ExceptionSetup, None, None]:
    from app.db.session import get_db
    from app.main import app

    injected_key: list[Any] = []

    def _setup(
        *,
        exception_class: type[Exception] = HTTPException,
        status_code: int = 500,
        detail: str = "An unexpected error occurred. Please try again later.",
    ) -> MagicMock:
        mock_session = cast(MagicMock, mocker.MagicMock())

        if exception_class == HTTPException:
            http_exception_class = cast(type[HTTPException], exception_class)
            mock_session.commit.side_effect = http_exception_class(
                status_code=status_code,
                detail=detail,
            )
        else:
            generic_exception_class = cast(type[Exception], exception_class)
            mock_session.commit.side_effect = generic_exception_class(detail)

        def override_get_db():
            yield mock_session

        app.dependency_overrides[get_db] = override_get_db
        injected_key.append(get_db)
        return mock_session

    try:
        yield _setup
    finally:
        for key in injected_key:
            app.dependency_overrides.pop(key, None)


def test_validation_exception_handler_handles_validation_error(
    client: TestClient,
) -> None:
    payload = build_temperature_payload(value=25.5, unit="X", recorded_at=None)

    response = post_temperature(client, payload=payload)

    assert response.status_code == 422

    body = response.json()
    _assert_validation_error_response(body)

    assert len(body["detail"]) == 1
    assert body["detail"][0]["input"] == payload["unit"]
    assert body["detail"][0]["loc"] == ["body", "unit"]
    assert body["detail"][0]["type"] == "enum"


def test_validation_exception_handler_handles_temperature_conversion_error(
    client: TestClient,
) -> None:
    payload = (
        '{"sensor_name":"lab-probe-1","value":1e309,'
        '"unit":"F","recorded_at":"2026-03-15T12:00:00+00:00"}'
    )

    response = post_temperature(
        client,
        content=payload,
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422

    body = response.json()
    _assert_validation_error_response(body)
    assert body["detail"] == (
        "Invalid temperature value. "
        "Please ensure the value is a valid decimal number."
    )


def test_validation_exception_handler_returns_request_id_in_response(
    client: TestClient,
) -> None:
    payload = build_temperature_payload(value=25.5, unit="X", recorded_at=None)

    request_id = "test-request-id"

    response = post_temperature(
        client,
        payload=payload,
        headers={"X-Request-ID": request_id},
    )

    assert response.status_code == 422

    body = response.json()
    _assert_validation_error_response(body, request_id=request_id)


@pytest.mark.parametrize(
    "status_code,error_name,detail_msg,leaked_msg",
    [
        (
            401,
            "Unauthorized",
            "Unauthorized",
            (
                "This is a generic unauthorized error message "
                "that should not be leaked to the client."
            ),
        ),
        (
            403,
            "Forbidden",
            "Forbidden",
            (
                "This is a generic forbidden error message "
                "that should not be leaked to the client."
            ),
        ),
        (
            404,
            "NotFound",
            "Resource not found.",
            (
                "This is a generic not found error message "
                "that should not be leaked to the client."
            ),
        ),
    ],
)
def test_http_exception_handler_handles_specific_http_exception(
    setup_exception_handler_tests: ExceptionSetup,
    error_client: TestClient,
    status_code: int,
    error_name: str,
    detail_msg: str,
    leaked_msg: str,
) -> None:
    setup_exception_handler_tests(status_code=status_code, detail=leaked_msg)

    payload = build_temperature_payload(sensor_name="lab-probe-2", value=30, unit="F")

    response = post_temperature(error_client, payload=payload)

    assert response.status_code == status_code
    assert_error_response(
        response.json(),
        error=error_name,
        status_code=status_code,
        detail=detail_msg,
        request_id=None,
    )
    assert leaked_msg not in response.json()["detail"]


@pytest.mark.parametrize(
    "status_code,error_name,detail_msg,expected_status,leaked_msg",
    [
        (
            402,
            "BadRequest",
            "A client error occurred. Please check your request and try again.",
            400,
            (
                "This is a generic payment required error message "
                "that should not be leaked to the client."
            ),
        ),
        (
            502,
            "InternalServerError",
            "An unexpected error occurred. Please try again later.",
            500,
            (
                "This is a generic bad gateway error message "
                "that should not be leaked to the client."
            ),
        ),
    ],
)
def test_http_exception_handler_handles_non_specific_http_exception(
    setup_exception_handler_tests: ExceptionSetup,
    error_client: TestClient,
    status_code: int,
    error_name: str,
    detail_msg: str,
    expected_status: int,
    leaked_msg: str,
) -> None:
    setup_exception_handler_tests(status_code=status_code, detail=leaked_msg)

    payload = build_temperature_payload(sensor_name="lab-probe-2", value=30, unit="F")

    response = post_temperature(error_client, payload=payload)

    assert response.status_code == expected_status
    assert_error_response(
        response.json(),
        error=error_name,
        status_code=expected_status,
        detail=detail_msg,
        request_id=None,
    )
    assert leaked_msg not in response.json()["detail"]


def test_http_exception_handler_returns_request_id_in_response(
    setup_exception_handler_tests: ExceptionSetup,
    error_client: TestClient,
) -> None:
    setup_exception_handler_tests(
        status_code=401,
        detail=(
            "This is a generic unauthorized error message that should not be "
            "leaked to the client."
        ),
    )

    payload = build_temperature_payload(sensor_name="lab-probe-2", value=30, unit="F")

    request_id = "test-request-id"

    response = post_temperature(
        error_client,
        payload=payload,
        headers={"X-Request-ID": request_id},
    )

    assert response.status_code == 401

    assert_error_response(
        response.json(),
        error="Unauthorized",
        status_code=401,
        detail="Unauthorized",
        request_id=request_id,
    )

    assert (
        "This is a generic unauthorized error message that should not be "
        "leaked to the client."
    ) not in response.json()["detail"]


@pytest.mark.parametrize(
    "db_error_detail",
    [
        pytest.param("DB error.", id="with-message"),
        pytest.param("", id="without-message"),
    ],
)
def test_exception_handler_handles_sqlalchemy_error(
    setup_exception_handler_tests: ExceptionSetup,
    error_client: TestClient,
    db_error_detail: str,
) -> None:
    mock_session = setup_exception_handler_tests(
        exception_class=SQLAlchemyError,
        detail=db_error_detail,
    )

    payload = build_temperature_payload(
        sensor_name="lab-probe-6",
        value=22.3,
        recorded_at=None,
    )

    response = post_temperature(error_client, payload=payload)

    assert response.status_code == 500
    _assert_internal_server_error_response(response.json())

    mock_session.rollback.assert_called_once()


def test_exception_handler_handles_temperature_service_exception(
    mocker: MockerFixture,
    error_client: TestClient,
) -> None:
    mocker.patch(
        "app.api.routes.store_temperature",
        side_effect=TemperatureServiceException(),
    )

    payload = build_temperature_payload(
        sensor_name="lab-probe-6",
        value=22.3,
        recorded_at=None,
    )

    response = post_temperature(error_client, payload=payload)

    assert response.status_code == 500
    _assert_internal_server_error_response(response.json())


def test_exception_handler_handles_generic_exception(
    mocker: MockerFixture,
    error_client: TestClient,
) -> None:
    mocker.patch("app.api.routes.store_temperature", side_effect=Exception("DB error"))

    payload = build_temperature_payload(
        sensor_name="lab-probe-4",
        value=25.5,
        recorded_at=None,
    )

    response = post_temperature(error_client, payload=payload)

    assert response.status_code == 500
    _assert_internal_server_error_response(response.json())


def test_exception_handler_does_not_leak_exception_message(
    mocker: MockerFixture,
    error_client: TestClient,
) -> None:
    mocker.patch(
        "app.api.routes.store_temperature",
        side_effect=Exception("DB error"),
    )

    payload = build_temperature_payload(
        sensor_name="lab-probe-5",
        value=22.0,
        recorded_at=None,
    )

    response = post_temperature(error_client, payload=payload)

    assert response.status_code == 500
    _assert_internal_server_error_response(response.json())

    assert "DB error" not in response.json()["detail"]


def test_generic_exception_handler_returns_request_id_in_response(
    mocker: MockerFixture,
    error_client: TestClient,
) -> None:
    mocker.patch("app.api.routes.store_temperature", side_effect=Exception("DB error"))

    payload = build_temperature_payload(
        sensor_name="lab-probe-4",
        value=25.5,
        recorded_at=None,
    )

    request_id = "test-request-id"

    response = post_temperature(
        error_client,
        payload=payload,
        headers={"X-Request-ID": request_id},
    )

    assert response.status_code == 500
    _assert_internal_server_error_response(response.json(), request_id=request_id)
