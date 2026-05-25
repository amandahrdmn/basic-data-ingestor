import os

import pytest

from tests.fixtures import bootstrap as test_bootstrap


def test_configure_test_database_url_defaults_when_unset(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("PRODUCTION_DATABASE_URL", raising=False)
    monkeypatch.delenv("PYTEST_XDIST_WORKER", raising=False)

    test_bootstrap._configure_test_database_url()

    assert os.environ.get("DATABASE_URL") == test_bootstrap.TEST_DEFAULT_DATABASE_URL


def test_configure_test_database_url_raises_for_default_app_database_url(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", test_bootstrap.DEFAULT_APP_DATABASE_URL)
    monkeypatch.delenv("PRODUCTION_DATABASE_URL", raising=False)

    with pytest.raises(RuntimeError, match="Unsafe DATABASE_URL for pytest"):
        test_bootstrap._configure_test_database_url()


def test_configure_test_database_url_raises_for_production_database_url(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    production_url = "postgresql://prod.example.com:5432/prod_db"
    monkeypatch.setenv("DATABASE_URL", production_url)
    monkeypatch.setenv("PRODUCTION_DATABASE_URL", production_url)

    with pytest.raises(RuntimeError, match="Unsafe DATABASE_URL for pytest"):
        test_bootstrap._configure_test_database_url()


def test_configure_test_database_url_allows_custom_explicit_database_url(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    custom_url = "sqlite:///./my-local-test.sqlite3"
    monkeypatch.setenv("DATABASE_URL", custom_url)
    monkeypatch.setenv("PRODUCTION_DATABASE_URL", "postgresql://prod/db")
    monkeypatch.delenv("PYTEST_XDIST_WORKER", raising=False)

    test_bootstrap._configure_test_database_url()

    assert os.environ.get("DATABASE_URL") == custom_url


@pytest.mark.parametrize(
    ("database_url", "worker_id", "expected"),
    [
        pytest.param(
            test_bootstrap.TEST_DEFAULT_DATABASE_URL,
            "gw3",
            "sqlite:///test_readings_gw3.sqlite3",
            id="default-sqlite-suffixed",
        ),
        pytest.param(
            "sqlite:///./my-local-test.sqlite3",
            "gw2",
            "sqlite:///my-local-test_gw2.sqlite3",
            id="custom-sqlite-suffixed",
        ),
        pytest.param(
            "sqlite:///:memory:",
            "gw4",
            "sqlite:///:memory:",
            id="in-memory-unchanged",
        ),
        pytest.param(
            None,
            "gw1",
            "sqlite:///test_readings_gw1.sqlite3",
            id="defaults-then-suffixes-under-worker",
        ),
        pytest.param(
            "sqlite:///./test_readings.sqlite3?mode=ro",
            "gw7",
            "sqlite:///test_readings_gw7.sqlite3?mode=ro",
            id="preserves-query",
        ),
        pytest.param(
            "sqlite:///./test_readings.sqlite3#meta",
            "gw8",
            "sqlite:///test_readings_gw8.sqlite3#meta",
            id="preserves-fragment",
        ),
        pytest.param(
            "postgresql://localhost:5432/test_db",
            "gw9",
            "postgresql://localhost:5432/test_db",
            id="non-sqlite-unchanged",
        ),
    ],
)
def test_configure_test_database_url_worker_variants(
    monkeypatch: pytest.MonkeyPatch,
    database_url: str | None,
    worker_id: str,
    expected: str,
) -> None:
    monkeypatch.delenv("PRODUCTION_DATABASE_URL", raising=False)
    monkeypatch.setenv("PYTEST_XDIST_WORKER", worker_id)

    if database_url is None:
        monkeypatch.delenv("DATABASE_URL", raising=False)
    else:
        monkeypatch.setenv("DATABASE_URL", database_url)

    test_bootstrap._configure_test_database_url()

    assert os.environ.get("DATABASE_URL") == expected


def test_managed_test_db_uses_worker_suffixed_url_under_xdist(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    base_url = f"sqlite:///{tmp_path.as_posix()}/test.db"

    monkeypatch.setenv("PYTEST_XDIST_WORKER", "gw5")
    monkeypatch.setenv("DATABASE_URL", base_url)

    test_bootstrap._configure_test_database_url()

    suffixed_url = os.environ.get("DATABASE_URL")
    assert suffixed_url is not None
    assert "gw5" in suffixed_url, f"Worker suffix not found in {suffixed_url}"

    expected_suffixed_url = f"sqlite:///{tmp_path.as_posix()}/test_gw5.db"
    assert suffixed_url == expected_suffixed_url


@pytest.mark.parametrize(
    ("database_url",),
    [
        pytest.param("sqlite:///readings.sqlite3", id="relative-path"),
        pytest.param(
            "sqlite:///"
            + (test_bootstrap.PROJECT_ROOT / "readings.sqlite3").resolve().as_posix(),
            id="absolute-path",
        ),
        pytest.param("sqlite:///./readings.sqlite3?mode=ro", id="query-string"),
        pytest.param("sqlite:///./readings.sqlite3#prod", id="fragment"),
        # This path is percent-encoded but resolves to the same as the app DB path
        pytest.param(
            "sqlite:///./readings%2Esqlite3",
            id="percent-encoded",
        ),
    ],
)
def test_configure_test_database_url_raises_for_equivalent_app_db_paths(
    monkeypatch: pytest.MonkeyPatch,
    database_url: str,
) -> None:
    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.delenv("PRODUCTION_DATABASE_URL", raising=False)

    with pytest.raises(RuntimeError, match="Unsafe DATABASE_URL for pytest"):
        test_bootstrap._configure_test_database_url()


def test_configure_test_database_url_raises_for_symlinked_app_db(tmp_path, monkeypatch):
    """
    Symlinked DB paths that resolve to the app DB should be blocked.
    """
    from tests.fixtures import bootstrap as test_bootstrap

    app_db = test_bootstrap.PROJECT_ROOT / "readings.sqlite3"
    symlink_path = tmp_path / "symlinked.sqlite3"
    created_app_db = False
    try:
        if symlink_path.exists() or symlink_path.is_symlink():
            symlink_path.unlink()
        if not app_db.exists():
            app_db.touch()
            created_app_db = True

        symlink_path.symlink_to(app_db)
        symlink_url = f"sqlite:///{symlink_path.resolve().as_posix()}"
        monkeypatch.setenv("DATABASE_URL", symlink_url)
        monkeypatch.delenv("PRODUCTION_DATABASE_URL", raising=False)

        with pytest.raises(RuntimeError, match="Unsafe DATABASE_URL for pytest"):
            test_bootstrap._configure_test_database_url()
    finally:
        symlink_path.unlink(missing_ok=True)
        if created_app_db:
            app_db.unlink(missing_ok=True)
