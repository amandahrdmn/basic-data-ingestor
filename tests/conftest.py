import os
import sys
from collections.abc import Callable, Generator
from importlib import reload
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import ArgumentError, NoSuchModuleError
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[1]
configured_env_file = os.getenv("APP_ENV_FILE")
if configured_env_file:
    test_env_file = Path(configured_env_file)
    if not test_env_file.is_absolute():
        test_env_file = PROJECT_ROOT / test_env_file
else:
    test_env_file = PROJECT_ROOT / ".env.testing"

TEST_ENV_FILE = test_env_file
os.environ["APP_ENV_FILE"] = str(TEST_ENV_FILE)
TEST_DEFAULT_DATABASE_URL = "sqlite:///./test_readings.sqlite3"
DEFAULT_APP_DATABASE_URL = "sqlite:///./readings.sqlite3"

if not TEST_ENV_FILE.exists():
    raise FileNotFoundError(
        "Test env file not found: "
        f"{TEST_ENV_FILE}. Create it from .env.testing.example "
        "or set APP_ENV_FILE to a valid path before running pytest."
    )


def _configure_test_database_url() -> None:
    """
    Configure DATABASE_URL for tests with a safety rail.

    Policy:
    - If DATABASE_URL is unset, default to the test DB.
    - If DATABASE_URL is set to known unsafe URLs, fail fast.
    - Any other explicit DATABASE_URL value is allowed for flexibility.
    """

    configured_database_url = os.environ.get("DATABASE_URL")
    production_database_url = os.environ.get("PRODUCTION_DATABASE_URL")

    if configured_database_url is None:
        os.environ["DATABASE_URL"] = TEST_DEFAULT_DATABASE_URL
        return

    unsafe_urls = {DEFAULT_APP_DATABASE_URL}
    if production_database_url:
        unsafe_urls.add(production_database_url)

    if configured_database_url in unsafe_urls:
        raise RuntimeError(
            "Unsafe DATABASE_URL for pytest. "
            "Set DATABASE_URL to a dedicated test database URL, "
            "or unset DATABASE_URL to use the default test database "
            f"({TEST_DEFAULT_DATABASE_URL})."
        )


_configure_test_database_url()


def _reload_settings_module() -> None:
    import app.settings as settings_module

    reload(settings_module)


def _reset_db_runtime_if_loaded() -> None:
    db_session_module = sys.modules.get("app.db.session")
    if db_session_module is not None:
        try:
            db_session_module.reset_db_runtime()
        except (ArgumentError, NoSuchModuleError):
            # Some settings-only tests intentionally use non-SQLAlchemy URLs.
            # In those cases, we still want settings reload coverage without
            # forcing engine creation to succeed.
            pass


_reload_settings_module()
_reset_db_runtime_if_loaded()


@pytest.fixture
def db() -> Generator[Session, None, None]:
    from app.db import session as db_session

    db_session.reset_db_runtime()
    generator = db_session.get_db()
    session = next(generator)
    try:
        yield session
    finally:
        generator.close()


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def error_client() -> Generator[TestClient, None, None]:
    from app.main import app

    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


# Env keys managed by settings tests.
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
    """
    Unified settings/env isolation fixture.

    Setup:
      - Snapshot current env vars used by app.settings
      - Clear managed vars and reload settings

    Test helper:
      - Optionally write temp env file contents
      - Optionally set APP_ENV_FILE
      - Optionally apply env overrides
      - Reload settings

    Teardown:
      - Restore original env snapshot
      - Reload settings
    """
    original_env = {key: os.environ.get(key) for key in _SETTINGS_ENV_KEYS}
    counter = 0

    def _apply(
        *,
        env_contents: str | None = None,
        app_env_file: str | None = None,
        env_overrides: dict[str, str] | None = None,
    ) -> Path | None:
        nonlocal counter

        for key in _SETTINGS_ENV_KEYS:
            os.environ.pop(key, None)

        env_path: Path | None = None
        if env_contents is not None:
            env_path = tmp_path / f"settings_{counter}.env"
            counter += 1
            env_path.write_text(env_contents)
            os.environ["APP_ENV_FILE"] = str(env_path)
        elif app_env_file is not None:
            env_path = Path(app_env_file)
            os.environ["APP_ENV_FILE"] = app_env_file

        if env_overrides:
            for key, value in env_overrides.items():
                os.environ[key] = value

        _reload_settings_module()
        _reset_db_runtime_if_loaded()
        return env_path

    # Baseline isolation before test body executes.
    _apply()
    yield _apply

    for key in _SETTINGS_ENV_KEYS:
        os.environ.pop(key, None)
    for key, value in original_env.items():
        if value is not None:
            os.environ[key] = value
    _reload_settings_module()
    _reset_db_runtime_if_loaded()


@pytest.fixture()
def isolate_dependency_overrides() -> Generator[None, None, None]:
    from app.main import app

    original_overrides = dict(app.dependency_overrides)
    app.dependency_overrides.clear()
    yield
    app.dependency_overrides.clear()
    app.dependency_overrides.update(original_overrides)
