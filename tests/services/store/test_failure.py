import typing
from datetime import datetime

import pytest
from pytest_mock import MockerFixture
from sqlalchemy.exc import SQLAlchemyError

from app.enums.temperature import TemperatureUnit
from app.errors.errors import (
    TemperatureServiceException,
    TemperatureValidationException,
)
from app.schemas import TemperatureCreateRequest
from app.services.temperature import store_temperature


@pytest.fixture
def setup_mock_session(mocker: MockerFixture) -> typing.Callable[..., typing.Any]:
    def _setup(
        exception_class: type[Exception] | None = None,
        exception_message: str | None = None,
    ) -> typing.Any:
        mock_session = mocker.MagicMock()

        if exception_class is not None:
            mock_session.commit.side_effect = exception_class(exception_message)

        return mock_session

    return _setup


def test_service_raises_TemperatureValidationException_for_invalid_value(
    setup_mock_session: typing.Callable[..., typing.Any],
) -> None:
    payload = TemperatureCreateRequest(
        sensor_name="Test Sensor",
        value=float("nan"),
        unit=TemperatureUnit.C,
        recorded_at=datetime.fromisoformat("2026-03-15T12:00:00+00:00"),
    )

    mock_session = setup_mock_session()

    with pytest.raises(
        TemperatureValidationException,
        match=(
            "Invalid temperature value. "
            "Please ensure the value is a valid decimal number."
        ),
    ):
        store_temperature(payload, mock_session)

    mock_session.rollback.assert_not_called()


def test_service_raises_TemperatureServiceException_and_rolls_back_db_for_db_error_with_message(  # noqa: E501
    setup_mock_session: typing.Callable[..., typing.Any],
) -> None:
    payload = TemperatureCreateRequest(
        sensor_name="Test Sensor",
        value=23.5,
        unit=TemperatureUnit.C,
        recorded_at=datetime.fromisoformat("2026-03-15T12:00:00+00:00"),
    )

    mock_session = setup_mock_session(
        exception_class=SQLAlchemyError,
        exception_message="Database error",
    )

    with pytest.raises(TemperatureServiceException, match="Database error"):
        store_temperature(payload, mock_session)

    assert (
        mock_session.rollback.called
    ), "Expected session.rollback() to be called on DB error"


def test_service_raises_TemperatureServiceException_and_rolls_back_db_for_db_error_without_message(  # noqa: E501
    setup_mock_session: typing.Callable[..., typing.Any],
) -> None:
    payload = TemperatureCreateRequest(
        sensor_name="Test Sensor",
        value=23.5,
        unit=TemperatureUnit.C,
        recorded_at=datetime.fromisoformat("2026-03-15T12:00:00+00:00"),
    )

    mock_session = setup_mock_session(exception_class=SQLAlchemyError)

    with pytest.raises(
        TemperatureServiceException,
        match=(
            "An unexpected error occurred while storing the "
            "temperature reading. Please try again later."
        ),
    ):
        store_temperature(payload, mock_session)

    assert (
        mock_session.rollback.called
    ), "Expected session.rollback() to be called on DB error"
