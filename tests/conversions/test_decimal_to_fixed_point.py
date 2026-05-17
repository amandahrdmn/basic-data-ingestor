from typing import Any

import pytest

from app.conversions import decimal_to_fixed_point
from app.errors.errors import ConversionException


def test_decimal_to_fixed_point_returns_expected_value_and_multiplier() -> None:
    assert decimal_to_fixed_point(25.3) == (253, 10)


def test_decimal_to_fixed_point_supports_negative_values() -> None:
    assert decimal_to_fixed_point(-5.5) == (-55, 10)


def test_decimal_to_fixed_point_avoids_float_precision_truncation() -> None:
    assert decimal_to_fixed_point(2.675) == (2675, 1000)


def test_decimal_to_fixed_point_can_handle_zero() -> None:
    assert decimal_to_fixed_point(0) == (0, 1)


def test_decimal_to_fixed_point_can_return_multiplier_greater_than_10() -> None:
    assert decimal_to_fixed_point(0.0001) == (1, 10000)


def test_decimal_to_fixed_point_can_return_multiplier_of_1() -> None:
    assert decimal_to_fixed_point(123) == (123, 1)


def test_decimal_to_fixed_point_can_return_multiplier_of_1_for_float() -> None:
    assert decimal_to_fixed_point(1200.0) == (1200, 1)


def test_decimal_to_fixed_point_max_precision() -> None:
    assert decimal_to_fixed_point(0.0000000000000001) == (1, 10000000000000000)


def test_decimal_to_fixed_point_no_rounding_boundaries() -> None:
    assert decimal_to_fixed_point(0.00000000000000005) == (5, 100000000000000000)
    assert decimal_to_fixed_point(0.00000000000000015) == (15, 100000000000000000)


def test_decimal_to_fixed_point_rejects_unexpected_non_integer_exponent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class _FakeTuple:
        exponent = "F"

    class _FakeDecimal:
        def __init__(self, value: str) -> None:
            self.value = value

        def normalize(self) -> "_FakeDecimal":
            return self

        def as_tuple(self) -> _FakeTuple:
            return _FakeTuple()

    monkeypatch.setattr(
        "app.conversions.temperature.Decimal", lambda value: _FakeDecimal(value)
    )

    with pytest.raises(ConversionException, match="Value must be finite."):
        decimal_to_fixed_point(1.23)


@pytest.mark.parametrize("decimal_value", [float("nan"), float("inf"), float("-inf")])
def test_decimal_to_fixed_point_rejects_non_finite_values(
    decimal_value: float,
) -> None:
    with pytest.raises(ConversionException, match="Value must be finite."):
        decimal_to_fixed_point(decimal_value)


@pytest.mark.parametrize("value", [None, [], {}, "25.3", True])
def test_decimal_to_fixed_point_rejects_non_numeric_values(value: Any) -> None:
    with pytest.raises(ConversionException, match="Value must be a float or int."):
        decimal_to_fixed_point(value)
