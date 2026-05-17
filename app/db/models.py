from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, DateTime, Enum, Integer, String, text
from sqlalchemy.orm import Mapped, mapped_column, validates
from sqlalchemy.types import TypeDecorator

from app.db.session import Base
from app.enums import TemperatureUnit


class UTCDateTime(TypeDecorator):
    """Custom SQLAlchemy type that enforces timezone-aware storage and retrieval.

    Ensures all stored timestamps are UTC with tzinfo stripped in the database,
    and restored as UTC on retrieval. Defense-in-depth validation (Pydantic already
    enforces AwareDatetime at the API boundary).
    """

    impl = DateTime
    cache_ok = True

    def process_bind_param(
        self, value: datetime | None, dialect: object
    ) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            # NOTE: This is also handled by Pydantic AwareDateTime, but adding
            # it here catches edge cases like direct SQL injection or ORM bypass
            raise ValueError("recorded_at must include timezone information")
        return value.astimezone(timezone.utc).replace(tzinfo=None)

    def process_result_value(
        self, value: datetime | None, dialect: object
    ) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


class Temperature(Base):
    __tablename__ = "temperature"
    __table_args__ = (
        CheckConstraint(
            "multiplier > 0",
            name="ck_temperature_multiplier_positive",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sensor_name: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    value: Mapped[int] = mapped_column(Integer, nullable=False)
    multiplier: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("1"),
    )
    unit: Mapped[str] = mapped_column(
        Enum(
            *TemperatureUnit.options(),
            name="temperature_unit",
            native_enum=False,
        ),
        nullable=False,
    )
    recorded_at: Mapped[datetime] = mapped_column(
        UTCDateTime(),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        index=True,
    )

    @validates("multiplier")
    def validate_multiplier(self, key: str, value: int) -> int:
        if value <= 0:
            raise ValueError("Multiplier must be greater than 0.")
        return value
