from typing import Any

import pytest

from app.conversions import decimal_to_fixed_point
from app.errors.errors import ConversionException


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        pytest.param(25.3, (253, 10), id="basic-float"),
        pytest.param(-5.5, (-55, 10), id="negative-float"),
        pytest.param(2.675, (2675, 1000), id="precision-safe-float"),
        pytest.param(0, (0, 1), id="zero"),
        pytest.param(0.0001, (1, 10000), id="small-float-large-multiplier"),
        pytest.param(123, (123, 1), id="integer-multiplier-one"),
        pytest.param(1200.0, (1200, 1), id="integer-like-float"),
        pytest.param(
            0.0000000000000001,
            (1, 10000000000000000),
            id="max-precision",
        ),
        pytest.param(
            0.00000000000000005,
            (5, 100000000000000000),
            id="boundary-low",
        ),
        pytest.param(
            0.00000000000000015,
            (15, 100000000000000000),
            id="boundary-high",
        ),
    ],
)
def test_decimal_to_fixed_point_numeric_conversions(
    value: float | int,
    expected: tuple[int, int],
) -> None:
    assert decimal_to_fixed_point(value) == expected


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
