from pathlib import Path
from uuid import uuid4

import pytest

import app.settings as settings_module
from app.db import session as db_session


def test_settings_uses_app_env_file_when_set(settings_env) -> None:
    settings_env(
        env_contents=(
            "APP_NAME=test-app-name\n"
            "API_HOST=test-app-host\n"
            "API_PORT=1234\n"
            "DATABASE_URL=test-database-url\n"
        )
    )

    assert settings_module.APP_NAME == "test-app-name"
    assert settings_module.API_HOST == "test-app-host"
    assert settings_module.API_PORT == 1234
    assert settings_module.get_database_url() == "test-database-url"


def test_settings_handles_absolute_app_env_file_path(settings_env, tmp_path) -> None:
    env_path = tmp_path / "absolute.env"
    env_path.write_text(
        "APP_NAME=test-app-name\n"
        "API_HOST=test-app-host\n"
        "API_PORT=1234\n"
        "DATABASE_URL=test-database-url\n"
    )

    settings_env(app_env_file=str(env_path.resolve()))

    assert settings_module.ENV_FILE.is_absolute()
    assert settings_module.APP_NAME == "test-app-name"
    assert settings_module.API_HOST == "test-app-host"
    assert settings_module.API_PORT == 1234
    assert settings_module.get_database_url() == "test-database-url"


def test_settings_uses_default_env_file_when_app_env_file_unset(settings_env) -> None:
    settings_env()

    default_env = settings_module.DEFAULT_ENV_FILE
    if default_env.exists():
        expected = {}
        with open(default_env) as fh:
            for line in fh:
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    key, _, val = line.partition("=")
                    expected[key.strip()] = val.strip()

        if "APP_NAME" in expected:
            assert settings_module.APP_NAME == expected["APP_NAME"]
        if "API_HOST" in expected:
            assert settings_module.API_HOST == expected["API_HOST"]
        if "API_PORT" in expected:
            assert settings_module.API_PORT == int(expected["API_PORT"])
    else:
        assert settings_module.APP_NAME == "basic-data-ingestor"
        assert settings_module.API_HOST == "0.0.0.0"
        assert settings_module.API_PORT == 8000


def test_get_database_url_updates_after_reload(settings_env) -> None:
    settings_env(env_contents="DATABASE_URL=test-database-url\n")
    url1 = settings_module.get_database_url()
    assert url1 == "test-database-url"

    settings_env(env_contents="DATABASE_URL=test-database-url-2\n")
    url2 = settings_module.get_database_url()

    assert url2 == "test-database-url-2"
    assert url1 != url2


def test_settings_falls_back_to_defaults_when_env_file_missing(settings_env) -> None:
    with pytest.warns(UserWarning, match="Config file '.*non_existent.env' not found"):
        settings_env(app_env_file="non_existent.env")

    assert settings_module.APP_NAME == "basic-data-ingestor"
    assert settings_module.API_HOST == "0.0.0.0"
    assert settings_module.API_PORT == 8000
    assert settings_module.get_database_url() == "sqlite:///./readings.sqlite3"


def test_settings_falls_back_to_hardcoded_defaults_when_env_file_missing(
    settings_env,
) -> None:
    default_env_file = settings_module.DEFAULT_ENV_FILE
    temp_path = default_env_file.with_suffix(".bak")
    renamed = False

    if default_env_file.exists():
        default_env_file.rename(temp_path)
        renamed = True

    try:
        with pytest.warns(UserWarning, match="Config file '.*\\.env' not found"):
            settings_env()

        assert settings_module.APP_NAME == "basic-data-ingestor"
        assert settings_module.API_HOST == "0.0.0.0"
        assert settings_module.API_PORT == 8000
        assert settings_module.get_database_url() == "sqlite:///./readings.sqlite3"
    finally:
        if renamed and temp_path.exists():
            temp_path.rename(default_env_file)
        settings_env()


def test_settings_env_var_overrides_env_file_value(settings_env) -> None:
    env_path = settings_env(env_contents="APP_NAME=file-app-name\n")
    assert env_path is not None

    settings_env(
        app_env_file=str(env_path),
        env_overrides={"APP_NAME": "env-var-app-name"},
    )

    assert settings_module.APP_NAME == "env-var-app-name"


def test_settings_parses_port_as_int(settings_env) -> None:
    settings_env(env_contents="API_PORT=1234\n")
    assert settings_module.API_PORT == 1234
    assert isinstance(settings_module.API_PORT, int)


def test_settings_parses_boolean_flags_if_present(settings_env) -> None:
    settings_env(env_contents="DEBUG=true\n")
    assert settings_module.DEBUG is True


def test_settings_resolves_relative_app_env_file_against_project_root(
    settings_env,
) -> None:
    project_root = Path(__file__).resolve().parents[2]
    relative_name = f".tmp_settings_relative_{uuid4().hex}.env"
    absolute_env_path = project_root / relative_name

    absolute_env_path.write_text(
        "APP_NAME=relative-app\n"
        "API_HOST=relative-host\n"
        "API_PORT=4321\n"
        "DATABASE_URL=sqlite:///./relative.sqlite3\n"
    )

    try:
        settings_env(app_env_file=relative_name)

        assert settings_module.ENV_FILE == absolute_env_path.resolve()
        assert settings_module.APP_NAME == "relative-app"
        assert settings_module.API_HOST == "relative-host"
        assert settings_module.API_PORT == 4321
        assert settings_module.get_database_url() == "sqlite:///./relative.sqlite3"
    finally:
        if absolute_env_path.exists():
            absolute_env_path.unlink()


def test_db_runtime_switches_when_app_env_file_changes(settings_env) -> None:
    settings_env(env_contents="DATABASE_URL=sqlite:///./switch_one.sqlite3\n")
    db_session.reset_db_runtime()

    first_url = str(db_session.engine.url)
    assert first_url == "sqlite:///./switch_one.sqlite3"

    settings_env(env_contents="DATABASE_URL=sqlite:///./switch_two.sqlite3\n")
    db_session.reset_db_runtime()

    second_url = str(db_session.engine.url)
    assert second_url == "sqlite:///./switch_two.sqlite3"
    assert first_url != second_url
