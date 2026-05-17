from app.docs.examples import (
    EXAMPLE_RECORDED_AT_TIMESTAMP,
    EXAMPLE_SENSOR_NAME_PRIMARY,
    EXAMPLE_SENSOR_NAME_SECONDARY,
)
from app.docs.temperature.model import TEMPERATURE_UNIT_OPTIONS

TemperatureCreateExample = dict[str, str | float]

TEMPERATURE_CREATE_EXAMPLE_WITH_RECORDED_AT: TemperatureCreateExample = {
    "sensor_name": EXAMPLE_SENSOR_NAME_PRIMARY,
    "value": 25.3,
    "unit": TEMPERATURE_UNIT_OPTIONS[0],
    "recorded_at": EXAMPLE_RECORDED_AT_TIMESTAMP,
}

TEMPERATURE_CREATE_EXAMPLE_WITHOUT_RECORDED_AT: TemperatureCreateExample = {
    "sensor_name": EXAMPLE_SENSOR_NAME_SECONDARY,
    "value": 74.2,
    "unit": TEMPERATURE_UNIT_OPTIONS[1],
}

TEMPERATURE_CREATE_MODEL_EXAMPLES: list[TemperatureCreateExample] = [
    TEMPERATURE_CREATE_EXAMPLE_WITH_RECORDED_AT,
    TEMPERATURE_CREATE_EXAMPLE_WITHOUT_RECORDED_AT,
]

TEMPERATURE_CREATE_BODY_OPENAPI_EXAMPLES = {
    "with_recorded_at": {
        "summary": "Celsius reading with explicit timestamp",
        "value": TEMPERATURE_CREATE_EXAMPLE_WITH_RECORDED_AT,
    },
    "without_recorded_at": {
        "summary": "Fahrenheit reading with default timestamp",
        "value": TEMPERATURE_CREATE_EXAMPLE_WITHOUT_RECORDED_AT,
    },
}

TEMPERATURE_CREATE_ROUTE_SUMMARY = "Create temperature reading"
TEMPERATURE_CREATE_ROUTE_DESCRIPTION = (
    "Validate and accept a temperature-create payload. "
    "Converts the provided temperature value to a fixed point value and a "
    "multiplier and stores the reading in the database. If the recorded_at "
    "timestamp is not provided, the current UTC time will be used. Returns "
    "the created temperature reading with its assigned ID and recorded_at "
    "timestamp."
)
TEMPERATURE_CREATE_BODY_DESCRIPTION = (
    "Temperature-create payload with sensor_name, numeric value, unit, and optional "
    "timezone-aware recorded_at timestamp."
)

TEMPERATURE_CREATE_VALUE_DESCRIPTION = (
    "Measured temperature as an integer or floating-point value."
)
TEMPERATURE_CREATE_VALUE_EXAMPLES = [25.3, 30, 34]
