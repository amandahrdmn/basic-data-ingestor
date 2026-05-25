from pathlib import Path
from uuid import uuid4

import pytest

import app.settings as settings_module
from app.db import session as db_session


def _assert_basic_settings(
    *,
    app_name: str,
    api_host: str,
    api_port: int,
    database_url: str,
) -> None:
    assert settings_module.APP_NAME == app_name
    assert settings_module.API_HOST == api_host
    assert settings_module.API_PORT == api_port
    assert settings_module.get_database_url() == database_url


@pytest.mark.parametrize(
    "config_source",
    [
        pytest.param("settings-env", id="settings-env"),
        pytest.param("absolute-path", id="absolute-path"),
    ],
)
def test_settings_loads_values_from_supported_sources(
    settings_env,
    tmp_path,
    config_source: str,
) -> None:
    env_contents = (
        "APP_NAME=test-app-name\n"
        "API_HOST=test-app-host\n"
        "API_PORT=1234\n"
        "DATABASE_URL=test-database-url\n"
    )

    if config_source == "settings-env":
        settings_env(env_contents=env_contents)
    else:
        env_path = tmp_path / "absolute.env"
        env_path.write_text(env_contents)
        settings_env(app_env_file=str(env_path.resolve()))
        assert settings_module.ENV_FILE.is_absolute()

    _assert_basic_settings(
        app_name="test-app-name",
        api_host="test-app-host",
        api_port=1234,
        database_url="test-database-url",
    )


def test_settings_uses_default_env_file_when_app_env_file_unset(settings_env) -> None:
    import warnings

    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore", message="Config file.*not found", category=UserWarning
        )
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

    # Verify that after settings reload, a new call to get_database_url reflects
    # the updated environment value. This is critical for tests that need to
    # monkeypatch the DATABASE_URL mid-test.
    settings_env(env_contents="DATABASE_URL=updated-database-url\n")
    url2 = settings_module.get_database_url()
    assert url2 == "updated-database-url"
    assert url1 != url2


def test_get_database_url_works_with_monkeypatch_via_os_environ(
    settings_env, monkeypatch
) -> None:
    """Verify get_database_url is dynamic and responds to os.environ changes.

    Tests can call monkeypatch.setenv("DATABASE_URL", ...) after module import
    and get_database_url will reflect the new value WITHOUT requiring a settings
    module reload. This is the key property that makes test isolation work.
    """
    settings_env(env_contents="DATABASE_URL=original-url\n")
    assert settings_module.get_database_url() == "original-url"

    # Monkeypatch the environment variable directly
    monkeypatch.setenv("DATABASE_URL", "monkeypatched-url")

    # get_database_url should see the new value immediately without reload
    assert settings_module.get_database_url() == "monkeypatched-url"


def test_settings_falls_back_to_defaults_when_env_file_missing(settings_env) -> None:
    with pytest.warns(UserWarning, match="Config file '.*non_existent.env' not found"):
        settings_env(app_env_file="non_existent.env")

    _assert_basic_settings(
        app_name="basic-data-ingestor",
        api_host="0.0.0.0",
        api_port=8000,
        database_url="sqlite:///./readings.sqlite3",
    )


def test_settings_falls_back_to_hardcoded_defaults_when_env_file_missing(
    settings_env,
    tmp_path: Path,
) -> None:
    # Use a tmp_path-based path that is guaranteed not to exist, rather than
    # renaming the real .env on disk (which risks corruption if the test is
    # interrupted or runs concurrently).
    non_existent_env = tmp_path / "hardcoded_defaults_test.env"
    assert not non_existent_env.exists()

    with pytest.warns(
        UserWarning, match="Config file '.*hardcoded_defaults_test\\.env' not found"
    ):
        settings_env(app_env_file=str(non_existent_env))

    _assert_basic_settings(
        app_name="basic-data-ingestor",
        api_host="0.0.0.0",
        api_port=8000,
        database_url="sqlite:///./readings.sqlite3",
    )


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
        _assert_basic_settings(
            app_name="relative-app",
            api_host="relative-host",
            api_port=4321,
            database_url="sqlite:///./relative.sqlite3",
        )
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
