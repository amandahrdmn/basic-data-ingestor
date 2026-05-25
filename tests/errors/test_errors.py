import pytest

from app.errors.messages import (
    CONVERSION_FAILURE,
    TEMPERATURE_SERVICE_ERROR,
    TEMPERATURE_VALIDATION_ERROR,
)


@pytest.mark.parametrize(
    ("exception_name", "default_message"),
    [
        pytest.param("ConversionException", CONVERSION_FAILURE, id="conversion"),
        pytest.param(
            "TemperatureServiceException",
            TEMPERATURE_SERVICE_ERROR,
            id="service",
        ),
        pytest.param(
            "TemperatureValidationException",
            TEMPERATURE_VALIDATION_ERROR,
            id="validation",
        ),
    ],
)
def test_error_class_default_messages(
    exception_name: str,
    default_message: str,
) -> None:
    from app.errors import errors

    exception_class = getattr(errors, exception_name)
    exc = exception_class()
    assert str(exc) == default_message


@pytest.mark.parametrize(
    "exception_name",
    [
        pytest.param("ConversionException", id="conversion"),
        pytest.param("TemperatureServiceException", id="service"),
        pytest.param("TemperatureValidationException", id="validation"),
    ],
)
def test_error_class_custom_messages(exception_name: str) -> None:
    from app.errors import errors

    exception_class = getattr(errors, exception_name)
    custom_message = f"Custom message for {exception_name}"
    exc = exception_class(custom_message)
    assert str(exc) == custom_message


def test_temperature_not_found_exception_default_message():
    from app.errors import errors

    exc = errors.TemperatureNotFoundException(temperature_id=123)
    assert str(exc) == "Temperature record with id 123 not found."


def test_temperature_not_found_exception_custom_message():
    from app.errors import errors

    custom_message = "Custom temperature not found error message."
    exc = errors.TemperatureNotFoundException(
        temperature_id=123, message=custom_message
    )
    assert str(exc) == custom_message


def test_error_classes_parametrized_default_and_custom_messages():
    from app.errors import errors

    error_classes = [
        errors.ConversionException,
        errors.TemperatureServiceException,
        errors.TemperatureValidationException,
    ]

    for error_class in error_classes:
        exc_default = error_class()
        assert str(exc_default) != ""

        custom_message = f"Custom message for {error_class.__name__}"
        exc_custom = error_class(custom_message)
        assert str(exc_custom) == custom_message
