from app.errors.messages import (
    CONVERSION_FAILURE,
    TEMPERATURE_SERVICE_ERROR,
    TEMPERATURE_VALIDATION_ERROR,
)


def test_conversion_exception_default_message():
    from app.errors import errors

    exc = errors.ConversionException()
    assert str(exc) == CONVERSION_FAILURE


def test_conversion_exception_custom_message():
    from app.errors import errors

    custom_message = "Custom conversion error message."
    exc = errors.ConversionException(custom_message)
    assert str(exc) == custom_message


def test_temperature_service_exception_default_message():
    from app.errors import errors

    exc = errors.TemperatureServiceException()
    assert str(exc) == TEMPERATURE_SERVICE_ERROR


def test_temperature_service_exception_custom_message():
    from app.errors import errors

    custom_message = "Custom temperature service error message."
    exc = errors.TemperatureServiceException(custom_message)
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


def test_temperature_validation_exception_default_message():
    from app.errors import errors

    exc = errors.TemperatureValidationException()
    assert str(exc) == TEMPERATURE_VALIDATION_ERROR


def test_temperature_validation_exception_custom_message():
    from app.errors import errors

    custom_message = "Custom temperature validation error message."
    exc = errors.TemperatureValidationException(custom_message)
    assert str(exc) == custom_message


def test_error_classes_parametrized_default_and_custom_messages():
    from app.errors import errors

    error_classes = [
        errors.ConversionException,
        errors.TemperatureServiceException,
        errors.TemperatureValidationException,
    ]

    for error_class in error_classes:
        # Test default message
        exc_default = error_class()
        assert str(exc_default) != ""

        # Test custom message
        custom_message = f"Custom message for {error_class.__name__}"
        exc_custom = error_class(custom_message)
        assert str(exc_custom) == custom_message
