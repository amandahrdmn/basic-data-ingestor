from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _make_alembic_config(database_url: str) -> Config:
    config = Config(str(PROJECT_ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(PROJECT_ROOT / "migrations"))
    config.set_main_option("sqlalchemy.url", database_url)
    return config


def test_migration_upgrade_and_downgrade_cycle(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sqlite_path = tmp_path / "migration_test.sqlite3"
    database_url = f"sqlite:///{sqlite_path}"
    monkeypatch.setenv("DATABASE_URL", database_url)
    config = _make_alembic_config(database_url)

    command.upgrade(config, "head")

    upgraded_engine = create_engine(database_url)
    try:
        inspector = inspect(upgraded_engine)
        table_names = set(inspector.get_table_names())
        assert "temperature" in table_names

        columns = {column["name"] for column in inspector.get_columns("temperature")}
        assert {
            "id",
            "sensor_name",
            "value",
            "multiplier",
            "unit",
            "recorded_at",
        }.issubset(columns)

        index_names = {index["name"] for index in inspector.get_indexes("temperature")}
        assert {
            "ix_temperature_sensor_name",
            "ix_temperature_recorded_at",
        }.issubset(index_names)

        check_constraints = inspector.get_check_constraints("temperature")
        assert any(
            constraint.get("name") == "ck_temperature_multiplier_positive"
            or "multiplier > 0" in (constraint.get("sqltext") or "")
            for constraint in check_constraints
        )
    finally:
        upgraded_engine.dispose()

    command.downgrade(config, "base")

    downgraded_engine = create_engine(database_url)
    try:
        inspector = inspect(downgraded_engine)
        assert "temperature" not in set(inspector.get_table_names())
    finally:
        downgraded_engine.dispose()
