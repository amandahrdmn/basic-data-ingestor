import os
from collections.abc import Callable, Generator
from pathlib import Path

import pytest

from tests.fixtures.bootstrap import (
    TEST_ENV_FILE,
    _reload_settings_module,
    _reset_db_runtime_if_loaded,
)
from tests.fixtures.envswap import apply_environ

_SETTINGS_ENV_KEYS = (
    "APP_ENV_FILE",
    "APP_NAME",
    "API_HOST",
    "API_PORT",
    "DEBUG",
    "DATABASE_URL",
)


@pytest.fixture
def settings_env(tmp_path: Path) -> Generator[Callable[..., Path | None], None, None]:
    original_env = {key: os.environ.get(key) for key in _SETTINGS_ENV_KEYS}
    counter = 0

    def _apply(
        *,
        env_contents: str | None = None,
        app_env_file: str | None = None,
        env_overrides: dict[str, str | None] | None = None,
    ) -> Path | None:
        nonlocal counter

        # Build new overrides
        overrides: dict[str, str | None] = {key: None for key in _SETTINGS_ENV_KEYS}
        env_path: Path | None = None
        if env_contents is not None:
            env_path = tmp_path / f"settings_{counter}.env"
            counter += 1
            env_path.write_text(env_contents)
            overrides["APP_ENV_FILE"] = str(env_path)
        elif app_env_file is not None:
            env_path = Path(app_env_file)
            overrides["APP_ENV_FILE"] = app_env_file
        if env_overrides:
            overrides.update(env_overrides)

        # Apply overrides using the centralized envswap logic
        apply_environ(overrides)

        _reload_settings_module()
        _reset_db_runtime_if_loaded()
        return env_path

    # Baseline isolation before test body executes. Use test env file here to
    # avoid noisy warnings for missing project-root .env in unrelated tests.
    _apply(app_env_file=str(TEST_ENV_FILE))
    yield _apply

    # Persistently restore original environment after test, then reload
    apply_environ(original_env)
    _reload_settings_module()
    _reset_db_runtime_if_loaded()
