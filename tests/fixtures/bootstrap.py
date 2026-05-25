import os
import sys
from importlib import reload
from pathlib import Path

from sqlalchemy.exc import ArgumentError, NoSuchModuleError

from tests.fixtures.sqlite_url import (
    sqlite_urls_point_to_same_path,
)

# ── Constants ─────────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).resolve().parents[2]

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

# ── Helpers ───────────────────────────────────────────────────────────────────


def _configure_test_database_url() -> None:
    configured_database_url = os.environ.get("DATABASE_URL")
    production_database_url = os.environ.get("PRODUCTION_DATABASE_URL")

    unsafe_urls = {DEFAULT_APP_DATABASE_URL}
    if production_database_url:
        unsafe_urls.add(production_database_url)

    # If DATABASE_URL is not set, use the test default
    if configured_database_url is None:
        configured_database_url = TEST_DEFAULT_DATABASE_URL
        os.environ["DATABASE_URL"] = configured_database_url
    else:
        # If set, only override if unsafe
        is_unsafe = configured_database_url in unsafe_urls
        if not is_unsafe:
            is_unsafe = any(
                sqlite_urls_point_to_same_path(
                    configured_database_url,
                    unsafe_url,
                    PROJECT_ROOT,
                )
                for unsafe_url in unsafe_urls
            )
        if is_unsafe:
            raise RuntimeError(
                "Unsafe DATABASE_URL for pytest. "
                "Set DATABASE_URL to a dedicated test database URL, "
                "or unset DATABASE_URL to use the default test database "
                f"({TEST_DEFAULT_DATABASE_URL})."
            )

    # Always suffix for xdist if using a SQLite file DB (not memory)
    worker_id = os.getenv("PYTEST_XDIST_WORKER")
    if worker_id:
        from tests.fixtures.sqlite_url import sqlite_worker_database_url

        worker_database_url = sqlite_worker_database_url(
            configured_database_url,
            worker_id,
        )
        if worker_database_url != configured_database_url:
            os.environ["DATABASE_URL"] = worker_database_url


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


# ── Startup ───────────────────────────────────────────────────────────────────

# Run once at collection time: apply worker suffix, reload settings, reset engine.
_configure_test_database_url()
_reload_settings_module()
_reset_db_runtime_if_loaded()
