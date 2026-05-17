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
    return cast(str, _config("DATABASE_URL", cast=str, default=DEFAULT_DATABASE_URL))
