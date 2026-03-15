from __future__ import annotations

from enum import Enum


class TemperatureUnit(str, Enum):
    C = "C"
    F = "F"
    K = "K"

    @classmethod
    def options(cls) -> tuple[str, ...]:
        return tuple(unit.value for unit in cls)
