import os

import pytest

from tests import conftest as test_bootstrap


def test_configure_test_database_url_defaults_when_unset(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("PRODUCTION_DATABASE_URL", raising=False)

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

    test_bootstrap._configure_test_database_url()

    assert os.environ.get("DATABASE_URL") == custom_url
