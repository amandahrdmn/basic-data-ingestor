from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.conversions import decimal_to_fixed_point, fixed_point_to_decimal
from app.db.models import Temperature
from app.enums import TemperatureUnit
from app.errors.errors import (
    ConversionException,
    TemperatureServiceException,
    TemperatureValidationException,
)
from app.schemas import TemperatureCreateRequest, TemperatureReadResponse
from app.services.utils import _rollback_on_error


def store_temperature(
    payload: TemperatureCreateRequest, db_session: Session
) -> TemperatureReadResponse:
    try:
        converted_value, multiplier = decimal_to_fixed_point(payload.value)
    except ConversionException as e:
        # NOTE: TemperatureValidationException is a first-class validation path.
        # When raised by the service, error handlers return it as a 422 response.
        # This is distinct from RequestValidationError (Pydantic field validation)
        # and allows service-level checks (e.g., NaN/infinity) to be logged separately
        # for debugging while returning a generic user-facing message.

        raise TemperatureValidationException(
            message=(
                "Invalid temperature value. "
                "Please ensure the value is a valid decimal number."
            )
        ) from e

    temperature = Temperature(
        sensor_name=payload.sensor_name,
        value=converted_value,
        multiplier=multiplier,
        unit=payload.unit.value,
        recorded_at=payload.recorded_at,
    )

    try:
        with _rollback_on_error(db_session):
            db_session.add(temperature)
            db_session.commit()
            db_session.refresh(temperature)
    except SQLAlchemyError as e:
        raw_msg = str(e)
        message = (
            raw_msg
            if raw_msg and raw_msg != "None"
            else "An unexpected error occurred while storing the temperature reading. "
            "Please try again later."
        )
        raise TemperatureServiceException(message=message) from e

    return TemperatureReadResponse(
        id=temperature.id,
        sensor_name=temperature.sensor_name,
        value=fixed_point_to_decimal(temperature.value, temperature.multiplier),
        unit=TemperatureUnit(temperature.unit),
        recorded_at=temperature.recorded_at,
    )
