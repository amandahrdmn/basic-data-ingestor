from __future__ import annotations

from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Enum, Integer, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base
from app.enums import TemperatureUnit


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
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        index=True,
    )
