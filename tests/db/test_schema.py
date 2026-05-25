import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session


def test_multiplier_requires_positive_integer(db: Session) -> None:
    from sqlalchemy.exc import IntegrityError

    with pytest.raises(IntegrityError):
        db.execute(
            text(
                "INSERT INTO temperature "
                "(sensor_name, value, multiplier, unit, recorded_at) "
                "VALUES ('test_sensor', 25, -1, 'C', '2024-06-01T12:00:00')"
            )
        )
        db.commit()

    db.rollback()


def test_utcdatetime_stores_and_retrieves_utc_normalized_datetime(db: Session) -> None:
    """Verify UTC TypeDecorator normalizes timezones and preserves awareness.

    This test validates that the UTCDateTime custom type:
    1. Accepts timezone-aware datetimes from the API
    2. Stores them as UTC without tzinfo (SQLite limitation)
    3. Re-attaches UTC tzinfo on retrieval (never naïve)
    """
    from datetime import datetime, timedelta, timezone

    from app.db.models import Temperature

    # Create a temperature reading with timezone-aware datetime (EST offset)
    est_offset = timedelta(hours=-5)
    est_datetime = datetime(2026, 5, 15, 12, 0, 0, tzinfo=timezone(est_offset))

    temp = Temperature(
        sensor_name="utc-test-sensor",
        value=250,
        multiplier=1,
        unit="C",
        recorded_at=est_datetime,
    )
    db.add(temp)
    db.commit()
    created_id = temp.id

    # Expunge the session to force a fresh read from the database
    db.expunge_all()

    # Query it back directly - this will invoke the TypeDecorator's process_result_value
    retrieved = db.query(Temperature).filter_by(id=created_id).one()

    # Verify it's UTC-normalized (EST was -5 hours, so add 5 hours to original)
    expected_utc = est_datetime.astimezone(timezone.utc)
    assert retrieved.recorded_at == expected_utc
    assert retrieved.recorded_at.tzinfo == timezone.utc
    assert retrieved.recorded_at.utcoffset() == timedelta(0)


def test_utcdatetime_rejects_naive_datetime(db: Session) -> None:
    """Verify UTC TypeDecorator rejects naïve (timezone-unaware) datetimes.

    Even though Pydantic validates this at the API boundary, the TypeDecorator
    adds defense-in-depth to catch edge cases like direct ORM usage or SQL injection.
    """
    from datetime import datetime

    from sqlalchemy.exc import StatementError

    from app.db.models import Temperature

    # Create a naïve datetime (no tzinfo)
    naive_datetime = datetime(2026, 5, 15, 12, 0, 0)

    temp = Temperature(
        sensor_name="naive-test-sensor",
        value=180,
        multiplier=1,
        unit="F",
        recorded_at=naive_datetime,
    )
    db.add(temp)

    # Flush should raise via the TypeDecorator's process_bind_param
    with pytest.raises((StatementError, ValueError)):
        db.flush()
