from decimal import Decimal

import pytest

from app.conversions.temperature import fixed_point_to_decimal


def test_fixed_point_to_decimal_returns_expected_decimal() -> None:
    assert fixed_point_to_decimal(253, 10) == Decimal("25.3")


def test_fixed_point_to_decimal_supports_negative_values() -> None:
    assert fixed_point_to_decimal(-55, 10) == Decimal("-5.5")


@pytest.mark.parametrize("multiplier", [0, -1])
def test_fixed_point_to_decimal_rejects_non_positive_multiplier(
    multiplier: int,
) -> None:
    with pytest.raises(ValueError, match="greater than 0"):
        fixed_point_to_decimal(123, multiplier)
