"""
Settings module for the application.

SETTINGS DYNAMISM POLICY
------------------------
- APP_NAME, DEBUG, API_HOST, API_PORT, and ENV_FILE are loaded once at import time
    and are FROZEN for the process lifetime.
    - These are not re-evaluated if you monkeypatch os.environ or change .env files
        after import.
    - This is intentional for simplicity and performance; most tests do not need to
        change these values dynamically.
- DATABASE_URL is accessed via get_database_url(), which always re-reads the
    environment and .env file on each call.
    - This allows tests and runtime code to monkeypatch DATABASE_URL and have the
        change take effect immediately, without reloading the module.
    - This pattern is recommended for any settings that need to be changed
        dynamically in tests.

If you need other settings to be dynamic, refactor them to use getter functions
like get_database_url().
"""

import os
from pathlib import Path
from typing import cast

from starlette.config import Config

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE_VARIABLE = "APP_ENV_FILE"
DEFAULT_ENV_FILE = PROJECT_ROOT / ".env"


def _resolve_env_file() -> Path:
    configured_env_file = os.getenv(ENV_FILE_VARIABLE)

    if not configured_env_file:
        return DEFAULT_ENV_FILE

    env_file = Path(configured_env_file)

    if env_file.is_absolute():
        return env_file
    return PROJECT_ROOT / env_file


ENV_FILE = _resolve_env_file()

_config = Config(str(ENV_FILE))

# NOTE: All config values are loaded based on the precedence below:
# 1. The .env file specified by APP_ENV_FILE
# 2. The .env in the project root if APP_ENV_FILE is not set
# 3. Default values provided in the _config() calls below
APP_NAME = _config("APP_NAME", cast=str, default="basic-data-ingestor")
DEBUG = _config("DEBUG", cast=bool, default=False)
API_HOST = _config("API_HOST", cast=str, default="0.0.0.0")
API_PORT = _config("API_PORT", cast=int, default=8000)
DEFAULT_DATABASE_URL = "sqlite:///./readings.sqlite3"


def get_database_url() -> str:
    """Get the database URL, evaluating environment variables on each call.

    This getter function allows tests and runtime code to monkeypatch DATABASE_URL
    after module import time. The Config object re-reads from the .env file and
    environment on each invocation, so this is safe to call after os.environ changes.

    Returns:
        The DATABASE_URL from the configured .env file or os.environ, with a
        default SQLite path if neither is set.
    """
    return cast(str, _config("DATABASE_URL", cast=str, default=DEFAULT_DATABASE_URL))
