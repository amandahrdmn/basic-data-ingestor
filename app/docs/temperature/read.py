from __future__ import annotations

from decimal import Decimal

from app.docs.examples import EXAMPLE_RECORDED_AT_TIMESTAMP, EXAMPLE_SENSOR_NAME_PRIMARY
from app.docs.temperature.model import TEMPERATURE_UNIT_OPTIONS

TemperatureReadExample = dict[str, str | Decimal | float | int]

TEMPERATURE_READ_EXAMPLE_WITH_RECORDED_AT: TemperatureReadExample = {
    "id": 1,
    "sensor_name": EXAMPLE_SENSOR_NAME_PRIMARY,
    "value": Decimal("25.3"),
    "unit": TEMPERATURE_UNIT_OPTIONS[0],
    "recorded_at": EXAMPLE_RECORDED_AT_TIMESTAMP,
}

TEMPERATURE_READ_MODEL_EXAMPLES: list[TemperatureReadExample] = [
    TEMPERATURE_READ_EXAMPLE_WITH_RECORDED_AT,
]

TEMPERATURE_READ_ROUTE_SUMMARY = "Read all temperature readings"
TEMPERATURE_READ_ROUTE_DESCRIPTION = "Retrieve all temperature readings."

TEMPERATURE_READ_VALUE_DESCRIPTION = "Measured temperature as a Decimal value."
TEMPERATURE_READ_VALUE_EXAMPLES = [Decimal("25.3"), Decimal("30"), Decimal("34")]
