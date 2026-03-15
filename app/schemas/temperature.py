from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Annotated

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StrictFloat,
    StrictInt,
    StringConstraints,
)


class TemperatureUnit(str, Enum):
    C = "C"
    F = "F"
    K = "K"


SensorName = Annotated[str, StringConstraints(strict=True, max_length=128)]


class TemperatureCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sensor_name: SensorName
    value: StrictInt | StrictFloat
    unit: TemperatureUnit
    recorded_at: AwareDatetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
