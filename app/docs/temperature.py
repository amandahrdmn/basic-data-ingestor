from __future__ import annotations

from app.enums import TemperatureUnit

TEMPERATURE_UNIT_OPTIONS = TemperatureUnit.options()

TemperatureCreateExample = dict[str, str | float]
TemperatureReadExample = dict[str, str | float | int]

TEMPERATURE_CREATE_EXAMPLE_WITH_RECORDED_AT: TemperatureCreateExample = {
    "sensor_name": "lab-probe-1",
    "value": 25.3,
    "unit": TEMPERATURE_UNIT_OPTIONS[0],
    "recorded_at": "2026-03-15T12:00:00+00:00",
}

TEMPERATURE_CREATE_EXAMPLE_WITHOUT_RECORDED_AT: TemperatureCreateExample = {
    "sensor_name": "lab-probe-2",
    "value": 74.2,
    "unit": TEMPERATURE_UNIT_OPTIONS[1],
}

TEMPERATURE_CREATE_MODEL_EXAMPLES: list[TemperatureCreateExample] = [
    TEMPERATURE_CREATE_EXAMPLE_WITH_RECORDED_AT,
    TEMPERATURE_CREATE_EXAMPLE_WITHOUT_RECORDED_AT,
]

TEMPERATURE_READ_EXAMPLE_WITH_RECORDED_AT: TemperatureReadExample = {
    "id": 1,
    "sensor_name": "lab-probe-1",
    "value": 25.3,
    "unit": TEMPERATURE_UNIT_OPTIONS[0],
    "recorded_at": "2026-03-15T12:00:00+00:00",
}

TEMPERATURE_READ_MODEL_EXAMPLES: list[TemperatureReadExample] = [
    TEMPERATURE_READ_EXAMPLE_WITH_RECORDED_AT,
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
    "Validate and accept a temperature-create payload. Fixed-point conversion and "
    "DB persistence are intentionally not implemented in this lightweight route yet."
)
TEMPERATURE_CREATE_VALIDATION_ERROR_DESCRIPTION = (
    "Validation error for malformed or out-of-contract payload fields."
)
TEMPERATURE_CREATE_BODY_DESCRIPTION = (
    "Temperature-create payload with sensor_name, numeric value, unit, and optional "
    "timezone-aware recorded_at timestamp."
)

TEMPERATURE_READ_ROUTE_SUMMARY = "Read all temperature readings"
TEMPERATURE_READ_ROUTE_DESCRIPTION = "Retrieve all temperature readings."

TEMPERATURE_SENSOR_NAME_DESCRIPTION = "Sensor identifier (max length: 128 characters)."
TEMPERATURE_SENSOR_NAME_EXAMPLES = ["lab-probe-1"]

TEMPERATURE_ID_DESCRIPTION = "Unique identifier for the temperature reading."
TEMPERATURE_ID_EXAMPLES = [1]

TEMPERATURE_VALUE_DESCRIPTION = (
    "Measured temperature as an integer or floating-point value."
)
TEMPERATURE_VALUE_EXAMPLES = [25.3, 30]

TEMPERATURE_UNIT_DESCRIPTION = (
    f"Temperature unit. Supported values: {', '.join(TEMPERATURE_UNIT_OPTIONS)}."
)
TEMPERATURE_UNIT_EXAMPLES = [TEMPERATURE_UNIT_OPTIONS[0]]

TEMPERATURE_RECORDED_AT_DESCRIPTION = (
    "Timezone-aware reading timestamp. If omitted, current UTC time is used."
)
TEMPERATURE_RECORDED_AT_EXAMPLES = ["2026-03-15T12:00:00+00:00"]
