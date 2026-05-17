from __future__ import annotations

from app.docs.examples import EXAMPLE_RECORDED_AT_TIMESTAMP, EXAMPLE_SENSOR_NAME_PRIMARY
from app.enums import TemperatureUnit

TEMPERATURE_UNIT_OPTIONS = TemperatureUnit.options()

TEMPERATURE_SENSOR_NAME_DESCRIPTION = (
    "Sensor identifier (min length: 1, max length: 128 characters, trimmed)."
)
TEMPERATURE_SENSOR_NAME_EXAMPLES = [EXAMPLE_SENSOR_NAME_PRIMARY]

TEMPERATURE_ID_DESCRIPTION = "Unique identifier for the temperature reading."
TEMPERATURE_ID_EXAMPLES = [1]

TEMPERATURE_UNIT_DESCRIPTION = (
    f"Temperature unit. Supported values: {', '.join(TEMPERATURE_UNIT_OPTIONS)}."
)
TEMPERATURE_UNIT_EXAMPLES = [TEMPERATURE_UNIT_OPTIONS[0]]

TEMPERATURE_RECORDED_AT_DESCRIPTION = (
    "Timezone-aware reading timestamp. If omitted, current UTC time is used."
)
TEMPERATURE_RECORDED_AT_EXAMPLES = [EXAMPLE_RECORDED_AT_TIMESTAMP]
