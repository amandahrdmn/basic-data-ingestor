from app.enums import TemperatureUnit


def test_schemas_package_eager_exports() -> None:
    import app.schemas as schemas

    assert "TemperatureCreateRequest" in schemas.__all__
    assert "TemperatureUnit" in schemas.__all__
    assert schemas.TemperatureUnit is TemperatureUnit
