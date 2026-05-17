from decimal import Decimal

import pytest

from app.conversions import fixed_point_to_decimal
from app.errors.errors import ConversionException


def test_fixed_point_to_decimal_returns_expected_decimal() -> None:
    assert fixed_point_to_decimal(253, 10) == Decimal("25.3")


def test_fixed_point_to_decimal_supports_negative_values() -> None:
    assert fixed_point_to_decimal(-55, 10) == Decimal("-5.5")


def test_fixed_point_conversion_is_precise() -> None:
    assert fixed_point_to_decimal(123456789, 1000000) == Decimal("123.456789")


@pytest.mark.parametrize("multiplier", [0, -1])
def test_fixed_point_to_decimal_rejects_non_positive_multiplier(
    multiplier: int,
) -> None:
    with pytest.raises(ConversionException, match="greater than 0"):
        fixed_point_to_decimal(123, multiplier)
