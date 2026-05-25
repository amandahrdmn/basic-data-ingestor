from collections.abc import Generator

import pytest


@pytest.fixture
def isolate_dependency_overrides() -> Generator[None, None, None]:
    from app.main import app

    original_overrides = dict(app.dependency_overrides)
    app.dependency_overrides.clear()
    yield
    app.dependency_overrides.clear()
    app.dependency_overrides.update(original_overrides)
