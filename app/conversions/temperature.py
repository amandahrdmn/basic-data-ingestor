from decimal import Decimal
from math import isfinite


def fixed_point_to_decimal(value: int, multiplier: int) -> Decimal:
    if multiplier <= 0:
        raise ValueError("multiplier must be greater than 0")
    return Decimal(value) / Decimal(multiplier)


def decimal_to_fixed_point(value: float | int) -> tuple[int, int]:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError("value must be a float or int")

    if isinstance(value, int):
        return value, 1

    if not isfinite(value):
        raise ValueError("value must be finite")

    decimal_value = Decimal(str(value)).normalize()
    exponent = decimal_value.as_tuple().exponent

    if not isinstance(exponent, int):
        raise ValueError("value must be finite")

    multiplier = 1 if exponent >= 0 else 10 ** (-exponent)
    integer_value = int(decimal_value * Decimal(multiplier))
    return integer_value, multiplier
