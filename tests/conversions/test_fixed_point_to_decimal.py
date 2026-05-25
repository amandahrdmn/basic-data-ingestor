from decimal import Decimal

import pytest

from app.conversions import fixed_point_to_decimal
from app.errors.errors import ConversionException


@pytest.mark.parametrize(
    ("value", "multiplier", "expected"),
    [
        pytest.param(253, 10, Decimal("25.3"), id="basic"),
        pytest.param(-55, 10, Decimal("-5.5"), id="negative"),
        pytest.param(123456789, 1000000, Decimal("123.456789"), id="precise"),
    ],
)
def test_fixed_point_to_decimal_conversions(
    value: int,
    multiplier: int,
    expected: Decimal,
) -> None:
    assert fixed_point_to_decimal(value, multiplier) == expected


@pytest.mark.parametrize("multiplier", [0, -1])
def test_fixed_point_to_decimal_rejects_non_positive_multiplier(
    multiplier: int,
) -> None:
    with pytest.raises(ConversionException, match="greater than 0"):
        fixed_point_to_decimal(123, multiplier)
