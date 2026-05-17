from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import Enum, Integer, String
from sqlalchemy.orm import Session

from app.db.models import Temperature, UTCDateTime
from app.enums.temperature import TemperatureUnit


def test_temperature_model_table_name_registered():
    assert Temperature.__tablename__ == "temperature"


def test_temperature_model_columns_exist():
    assert hasattr(Temperature, "id")
    assert hasattr(Temperature, "sensor_name")
    assert hasattr(Temperature, "value")
    assert hasattr(Temperature, "multiplier")
    assert hasattr(Temperature, "unit")
    assert hasattr(Temperature, "recorded_at")


def test_temperature_model_non_nullable_columns():
    assert not Temperature.__table__.c.sensor_name.nullable
    assert not Temperature.__table__.c.value.nullable
    assert not Temperature.__table__.c.multiplier.nullable
    assert not Temperature.__table__.c.unit.nullable
    assert not Temperature.__table__.c.recorded_at.nullable


def test_temperature_model_column_python_types():
    assert isinstance(Temperature.__table__.c.id.type, Integer)
    assert isinstance(Temperature.__table__.c.sensor_name.type, String)
    assert isinstance(Temperature.__table__.c.value.type, Integer)
    assert isinstance(Temperature.__table__.c.multiplier.type, Integer)
    assert isinstance(Temperature.__table__.c.unit.type, Enum)
    assert isinstance(Temperature.__table__.c.recorded_at.type, UTCDateTime)


def test_temperature_model_round_trip_insert_query(db: Session):
    temperature_model = Temperature(
        sensor_name="test_sensor",
        value=25,
        multiplier=1,
        unit="C",
        recorded_at=datetime(2024, 6, 1, 12, 5, 0, tzinfo=timezone.utc),
    )

    db.add(temperature_model)
    db.commit()
    db.refresh(temperature_model)

    assert temperature_model.id is not None
    assert temperature_model.sensor_name == "test_sensor"
    assert temperature_model.value == 25
    assert temperature_model.multiplier == 1
    assert temperature_model.unit == "C"
    assert temperature_model.recorded_at.isoformat() == "2024-06-01T12:05:00+00:00"

    queried = db.query(Temperature).filter_by(id=temperature_model.id).first()
    assert queried is not None
    assert queried.sensor_name == "test_sensor"
    assert queried.recorded_at.isoformat() == "2024-06-01T12:05:00+00:00"


def test_temperature_model_id_autoincrements(db: Session):

    temperature_model_1 = Temperature(
        sensor_name="test_sensor_1",
        value=25,
        multiplier=1,
        unit="C",
        recorded_at=datetime(2024, 6, 1, 12, 5, 0, tzinfo=timezone.utc),
    )

    temperature_model_2 = Temperature(
        sensor_name="test_sensor_2",
        value=30,
        multiplier=1,
        unit="C",
        recorded_at=datetime(2024, 6, 1, 12, 10, 0, tzinfo=timezone.utc),
    )

    db.add(temperature_model_1)
    db.add(temperature_model_2)
    db.commit()

    db.refresh(temperature_model_1)
    db.refresh(temperature_model_2)

    assert temperature_model_1.id is not None
    assert temperature_model_2.id is not None
    assert temperature_model_2.id == temperature_model_1.id + 1


def test_temperature_model_recorded_at_default_applied_if_configured(db: Session):

    temperature_model = Temperature(
        sensor_name="test_sensor_default_time",
        value=20,
        multiplier=1,
        unit="C",
    )

    db.add(temperature_model)
    db.commit()
    db.refresh(temperature_model)

    assert temperature_model.recorded_at is not None


def test_temperature_model_rejects_null_required_field(db: Session):
    from sqlalchemy.exc import IntegrityError

    temperature_model = Temperature(
        value=20,
        multiplier=1,
        unit="C",
        recorded_at=datetime(2024, 6, 1, 12, 5, 0, tzinfo=timezone.utc),
    )

    db.add(temperature_model)

    pytest.raises(IntegrityError, db.commit)

    db.rollback()


def test_temperature_model_negative_multiplier_rejected():
    # @validates fires at assignment time, not commit
    with pytest.raises(ValueError, match="Multiplier must be greater than 0"):
        Temperature(
            sensor_name="test_sensor_negative_multiplier",
            value=20,
            multiplier=-1,
            unit="C",
            recorded_at=datetime(2024, 6, 1, 12, 5, 0, tzinfo=timezone.utc),
        )


def test_temperature_model_zero_multiplier_rejected():
    # @validates fires at assignment time, not commit
    with pytest.raises(ValueError, match="Multiplier must be greater than 0"):
        Temperature(
            sensor_name="test_sensor_zero_multiplier",
            value=20,
            multiplier=0,
            unit="C",
            recorded_at=datetime(2024, 6, 1, 12, 5, 0, tzinfo=timezone.utc),
        )


def test_temperature_model_preserves_utc_datetime_microseconds(db: Session):
    microsecond_datetime = datetime(2024, 6, 1, 12, 5, 1, 123456, tzinfo=timezone.utc)

    temperature_model = Temperature(
        sensor_name="test_sensor_with_microsecs_datetime",
        value=20,
        multiplier=1,
        unit="C",
        recorded_at=microsecond_datetime,
    )

    db.add(temperature_model)
    db.commit()
    db.refresh(temperature_model)

    queried = db.query(Temperature).filter_by(id=temperature_model.id).first()
    assert queried is not None
    assert queried.recorded_at == microsecond_datetime


def test_temperature_model_constraint_multiplier_positive():
    constraint = next(
        (
            c
            for c in Temperature.__table__.constraints
            if getattr(c, "name", None) == "ck_temperature_multiplier_positive"
        ),
        None,
    )
    assert constraint is not None
    assert "multiplier > 0" in str(constraint.sqltext)


def test_temperature_model_enum_unit_validation_path(db: Session):
    # SQLite does not enforce enum constraints at DB level.
    # Valid enum values persist correctly; invalid values are rejected by
    # the ORM/app layer.

    reading = Temperature(
        sensor_name="enum-probe",
        value=100,
        multiplier=1,
        unit=TemperatureUnit.K,
        recorded_at=datetime(2024, 1, 1, tzinfo=timezone.utc),
    )
    db.add(reading)
    db.commit()
    db.refresh(reading)

    assert reading.unit == TemperatureUnit.K


def test_utc_datetime_process_bind_param_returns_none_when_value_is_none():
    type_ = UTCDateTime()
    result = type_.process_bind_param(None, dialect=None)
    assert result is None


def test_utc_datetime_process_bind_param_strips_tzinfo_from_aware_datetime():
    type_ = UTCDateTime()
    aware = datetime(2024, 6, 1, 12, 0, 0, tzinfo=timezone.utc)
    result = type_.process_bind_param(aware, dialect=None)
    assert result.tzinfo is None
    assert result == datetime(2024, 6, 1, 12, 0, 0)


def test_utc_datetime_process_bind_param_raises_for_naive_datetime():
    type_ = UTCDateTime()
    naive = datetime(2024, 6, 1, 12, 0, 0)
    with pytest.raises(
        ValueError,
        match="recorded_at must include timezone information",
    ):
        type_.process_bind_param(naive, dialect=None)


def test_utc_datetime_process_result_value_returns_none_when_value_is_none():
    type_ = UTCDateTime()
    result = type_.process_result_value(None, dialect=None)
    assert result is None


def test_utc_datetime_process_result_value_attaches_utc_to_naive_datetime():
    type_ = UTCDateTime()
    naive = datetime(2024, 6, 1, 12, 0, 0)
    result = type_.process_result_value(naive, dialect=None)
    assert result.tzinfo == timezone.utc
    assert result == datetime(2024, 6, 1, 12, 0, 0, tzinfo=timezone.utc)


def test_utc_datetime_process_result_value_converts_aware_non_utc_to_utc():
    type_ = UTCDateTime()
    plus_two = timezone(timedelta(hours=2))
    aware = datetime(2024, 6, 1, 14, 0, 0, tzinfo=plus_two)
    result = type_.process_result_value(aware, dialect=None)
    assert result.tzinfo == timezone.utc
    assert result == datetime(2024, 6, 1, 12, 0, 0, tzinfo=timezone.utc)
