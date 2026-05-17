from typing import Any

from pydantic import BaseModel, ConfigDict

from app.errors.messages import (
    CONVERSION_FAILURE,
    TEMPERATURE_SERVICE_ERROR,
    TEMPERATURE_VALIDATION_ERROR,
)


class ErrorResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    error: str
    status_code: int
    detail: str | dict[str, Any] | list[dict[str, Any]] | None = None
    request_id: str | None = None


class ConversionException(Exception):
    def __init__(self, message: str | None = None) -> None:
        if message is None:
            message = CONVERSION_FAILURE
        super().__init__(message)


class TemperatureServiceException(Exception):
    def __init__(self, message: str | None = None) -> None:
        if message is None:
            message = TEMPERATURE_SERVICE_ERROR
        super().__init__(message)


class TemperatureNotFoundException(Exception):
    # TODO: this exception is not current used, but will be in future when
    # we implement a GET endpoint to retrieve a specific temperature record
    def __init__(self, temperature_id: int, message: str | None = None) -> None:
        if message is None:
            message = f"Temperature record with id {temperature_id} not found."
        super().__init__(message)


class TemperatureValidationException(Exception):
    def __init__(self, message: str | None = None) -> None:
        if message is None:
            message = TEMPERATURE_VALIDATION_ERROR
        super().__init__(message)
