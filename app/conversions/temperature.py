from decimal import Decimal


def fixed_point_to_decimal(value: int, multiplier: int) -> Decimal:
    if multiplier <= 0:
        raise ValueError("multiplier must be greater than 0")
    return Decimal(value) / Decimal(multiplier)
