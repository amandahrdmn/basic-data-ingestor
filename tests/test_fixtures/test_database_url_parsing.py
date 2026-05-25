from pathlib import Path

import pytest

from tests.fixtures.bootstrap import PROJECT_ROOT
from tests.fixtures.sqlite_url import (
    sqlite_path_from_url,
    sqlite_urls_point_to_same_path,
    sqlite_worker_database_url,
)


def _parse_sqlite_path(database_url: str) -> Path | None:
    return sqlite_path_from_url(database_url, PROJECT_ROOT)


@pytest.mark.parametrize(
    ("database_url", "expected"),
    [
        pytest.param("postgresql://localhost/test_db", None, id="non-sqlite"),
        pytest.param("sqlite:///:memory:", None, id="sqlite-memory"),
        pytest.param("sqlite:///", None, id="sqlite-empty"),
        pytest.param(
            "sqlite:///./edge_case.sqlite3",
            PROJECT_ROOT / Path("./edge_case.sqlite3"),
            id="sqlite-relative",
        ),
        pytest.param(
            "sqlite:////tmp/edge_case.sqlite3",
            Path("/tmp/edge_case.sqlite3"),
            id="sqlite-absolute",
        ),
        pytest.param(
            "sqlite:///./edge_case.sqlite3?mode=ro",
            PROJECT_ROOT / Path("./edge_case.sqlite3"),
            id="sqlite-query",
        ),
        pytest.param(
            "sqlite:///./edge_case.sqlite3#fragment",
            PROJECT_ROOT / Path("./edge_case.sqlite3"),
            id="sqlite-fragment",
        ),
        pytest.param(
            "sqlite:///./edge%20case.sqlite3",
            PROJECT_ROOT / Path("./edge case.sqlite3"),
            id="sqlite-percent-encoded",
        ),
    ],
)
def test_sqlite_path_from_url_parsing(database_url: str, expected: Path | None) -> None:
    assert _parse_sqlite_path(database_url) == expected


@pytest.mark.parametrize(
    ("database_url", "worker_id", "expected"),
    [
        pytest.param(
            "sqlite:///./edge_case.sqlite3",
            "gw3",
            "sqlite:///edge_case_gw3.sqlite3",
            id="suffixes-file-name",
        ),
        pytest.param(
            "sqlite:///./edge_case.sqlite3?mode=ro#meta",
            "gw4",
            "sqlite:///edge_case_gw4.sqlite3?mode=ro#meta",
            id="preserves-query-fragment",
        ),
        pytest.param(
            "postgresql://localhost/test_db",
            "gw1",
            "postgresql://localhost/test_db",
            id="non-sqlite-unchanged",
        ),
        pytest.param("sqlite:///", "gw2", "sqlite:///", id="empty-sqlite-unchanged"),
        pytest.param(
            "sqlite:///:memory:",
            "gw3",
            "sqlite:///:memory:",
            id="in-memory-unchanged",
        ),
    ],
)
def test_sqlite_worker_database_url_variants(
    database_url: str,
    worker_id: str,
    expected: str,
) -> None:
    assert sqlite_worker_database_url(database_url, worker_id) == expected


def test_sqlite_worker_database_url_is_idempotent_for_same_worker() -> None:
    base_url = "sqlite:///./edge_case.sqlite3"
    first = sqlite_worker_database_url(base_url, "gw3")
    second = sqlite_worker_database_url(first, "gw3")
    assert second == first


def test_sqlite_urls_point_to_same_path_for_relative_and_absolute_paths() -> None:
    absolute_url = f"sqlite:///{(PROJECT_ROOT / 'readings.sqlite3').as_posix()}"
    assert sqlite_urls_point_to_same_path(
        "sqlite:///./readings.sqlite3",
        absolute_url,
        PROJECT_ROOT,
    )


def test_sqlite_urls_point_to_same_path_ignores_query_and_fragment() -> None:
    assert sqlite_urls_point_to_same_path(
        "sqlite:///./readings.sqlite3?mode=ro",
        "sqlite:///./readings.sqlite3#prod",
        PROJECT_ROOT,
    )


def test_sqlite_urls_point_to_same_path_returns_false_for_non_sqlite() -> None:
    assert not sqlite_urls_point_to_same_path(
        "postgresql://localhost/app",
        "postgresql://localhost/app",
        PROJECT_ROOT,
    )
