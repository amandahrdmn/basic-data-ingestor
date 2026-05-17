from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Annotated, Any, cast

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StrictFloat,
    StrictInt,
    StringConstraints,
)

from app.docs.temperature.create import (
    TEMPERATURE_CREATE_MODEL_EXAMPLES,
    TEMPERATURE_CREATE_VALUE_DESCRIPTION,
    TEMPERATURE_CREATE_VALUE_EXAMPLES,
)
from app.docs.temperature.model import (
    TEMPERATURE_ID_DESCRIPTION,
    TEMPERATURE_ID_EXAMPLES,
    TEMPERATURE_RECORDED_AT_DESCRIPTION,
    TEMPERATURE_RECORDED_AT_EXAMPLES,
    TEMPERATURE_SENSOR_NAME_DESCRIPTION,
    TEMPERATURE_SENSOR_NAME_EXAMPLES,
    TEMPERATURE_UNIT_DESCRIPTION,
    TEMPERATURE_UNIT_EXAMPLES,
)
from app.docs.temperature.read import (
    TEMPERATURE_READ_MODEL_EXAMPLES,
    TEMPERATURE_READ_VALUE_DESCRIPTION,
    TEMPERATURE_READ_VALUE_EXAMPLES,
)
from app.enums import TemperatureUnit

SensorName = Annotated[
    str,
    StringConstraints(
        strict=True,
        max_length=128,
        min_length=1,
        strip_whitespace=True,
    ),
]


class TemperatureCreateRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": cast(Any, TEMPERATURE_CREATE_MODEL_EXAMPLES)},
    )

    sensor_name: SensorName = Field(
        description=TEMPERATURE_SENSOR_NAME_DESCRIPTION,
        examples=TEMPERATURE_SENSOR_NAME_EXAMPLES,
    )
    value: StrictInt | StrictFloat = Field(
        description=TEMPERATURE_CREATE_VALUE_DESCRIPTION,
        examples=TEMPERATURE_CREATE_VALUE_EXAMPLES,
    )
    unit: TemperatureUnit = Field(
        description=TEMPERATURE_UNIT_DESCRIPTION,
        examples=TEMPERATURE_UNIT_EXAMPLES,
    )
    recorded_at: AwareDatetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description=TEMPERATURE_RECORDED_AT_DESCRIPTION,
        examples=TEMPERATURE_RECORDED_AT_EXAMPLES,
    )


class TemperatureReadResponse(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": cast(Any, TEMPERATURE_READ_MODEL_EXAMPLES)},
    )

    sensor_name: SensorName = Field(
        description=TEMPERATURE_SENSOR_NAME_DESCRIPTION,
        examples=TEMPERATURE_SENSOR_NAME_EXAMPLES,
    )
    id: StrictInt = Field(
        description=TEMPERATURE_ID_DESCRIPTION,
        examples=TEMPERATURE_ID_EXAMPLES,
    )
    value: Decimal = Field(
        description=TEMPERATURE_READ_VALUE_DESCRIPTION,
        examples=TEMPERATURE_READ_VALUE_EXAMPLES,
    )
    unit: TemperatureUnit = Field(
        description=TEMPERATURE_UNIT_DESCRIPTION,
        examples=TEMPERATURE_UNIT_EXAMPLES,
    )
    recorded_at: AwareDatetime = Field(
        description=TEMPERATURE_RECORDED_AT_DESCRIPTION,
        examples=TEMPERATURE_RECORDED_AT_EXAMPLES,
    )
