import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session


def test_multiplier_requires_positive_integer(db: Session) -> None:
    """Verify the DB-level CHECK constraint rejects multiplier <= 0 via raw SQL."""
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
