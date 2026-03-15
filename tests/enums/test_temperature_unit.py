from app.enums import TemperatureUnit


def test_temperature_unit_options_returns_expected_tuple() -> None:
    assert TemperatureUnit.options() == ("C", "F", "K")


def test_temperature_unit_options_are_unique() -> None:
    values = TemperatureUnit.options()

    assert isinstance(values, tuple)
    assert len(values) == len(set(values))
