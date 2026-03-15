from app.enums import TemperatureUnit


def test_temperature_unit_options_returns_expected_tuple() -> None:
    assert TemperatureUnit.options() == ("C", "F", "K")


def test_temperature_unit_options_are_unique() -> None:
    values = TemperatureUnit.options()

    assert isinstance(values, tuple)
    assert len(values) == len(set(values))


def test_schemas_package_eager_exports() -> None:
    import app.schemas as schemas

    assert "TemperatureCreateRequest" in schemas.__all__
    assert "TemperatureUnit" in schemas.__all__
    assert schemas.TemperatureUnit is TemperatureUnit
