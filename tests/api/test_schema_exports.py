from app.enums import TemperatureUnit
from app.schemas import TemperatureReadResponse


def test_schemas_package_eager_exports() -> None:
    import app.schemas as schemas

    assert "TemperatureCreateRequest" in schemas.__all__
    assert "TemperatureReadResponse" in schemas.__all__
    assert "TemperatureUnit" in schemas.__all__
    assert schemas.TemperatureReadResponse is TemperatureReadResponse
    assert schemas.TemperatureUnit is TemperatureUnit
