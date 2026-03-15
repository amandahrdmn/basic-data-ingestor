"""create temperature table

Revision ID: 202603140001
Revises:
Create Date: 2026-03-14 00:01:00

"""

from collections.abc import Sequence
from typing import Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "202603140001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "temperature",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("sensor_name", sa.String(length=128), nullable=False),
        sa.Column("value", sa.Integer(), nullable=False),
        sa.Column(
            "multiplier", sa.Integer(), server_default=sa.text("1"), nullable=False
        ),
        sa.Column(
            "unit",
            sa.Enum("C", "F", "K", name="temperature_unit", native_enum=False),
            nullable=False,
        ),
        sa.Column(
            "recorded_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "multiplier > 0",
            name="ck_temperature_multiplier_positive",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_temperature_recorded_at", "temperature", ["recorded_at"], unique=False
    )
    op.create_index(
        "ix_temperature_sensor_name", "temperature", ["sensor_name"], unique=False
    )


def downgrade() -> None:
    op.drop_index("ix_temperature_sensor_name", table_name="temperature")
    op.drop_index("ix_temperature_recorded_at", table_name="temperature")
    op.drop_table("temperature")
