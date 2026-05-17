from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Body, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.docs.errors.responses import ERROR_RESPONSES, VALIDATION_ERROR_RESPONSE_DOC
from app.docs.temperature.create import (
    TEMPERATURE_CREATE_BODY_DESCRIPTION,
    TEMPERATURE_CREATE_BODY_OPENAPI_EXAMPLES,
    TEMPERATURE_CREATE_ROUTE_DESCRIPTION,
    TEMPERATURE_CREATE_ROUTE_SUMMARY,
)
from app.docs.temperature.read import (
    TEMPERATURE_READ_ROUTE_DESCRIPTION,
    TEMPERATURE_READ_ROUTE_SUMMARY,
)
from app.enums import TemperatureUnit
from app.schemas import TemperatureCreateRequest, TemperatureReadResponse
from app.services import store_temperature

router = APIRouter()


@router.get("/")
def read_root():
    return {"Hello": "World"}


@router.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}


@router.post(
    "/temperature",
    response_model=TemperatureReadResponse,
    status_code=status.HTTP_201_CREATED,
    summary=TEMPERATURE_CREATE_ROUTE_SUMMARY,
    description=TEMPERATURE_CREATE_ROUTE_DESCRIPTION,
    responses={
        status.HTTP_422_UNPROCESSABLE_CONTENT: VALIDATION_ERROR_RESPONSE_DOC,
        **ERROR_RESPONSES,
    },
)
def create_temperature(
    payload: Annotated[
        TemperatureCreateRequest,
        Body(
            description=TEMPERATURE_CREATE_BODY_DESCRIPTION,
            openapi_examples=TEMPERATURE_CREATE_BODY_OPENAPI_EXAMPLES,
        ),
    ],
    session: Annotated[Session, Depends(get_db)],
) -> TemperatureReadResponse:
    return store_temperature(payload, session)


@router.get(
    "/temperature",
    response_model=list[TemperatureReadResponse],
    status_code=status.HTTP_200_OK,
    summary=TEMPERATURE_READ_ROUTE_SUMMARY,
    description=TEMPERATURE_READ_ROUTE_DESCRIPTION,
)
def read_temperature() -> list[TemperatureReadResponse]:
    return [
        TemperatureReadResponse(
            sensor_name="lab-probe-1",
            id=1,
            value=Decimal("36.5"),
            unit=TemperatureUnit.C,
            recorded_at=datetime(
                2024, 6, 1, 12, 0, 0, tzinfo=timezone(timedelta(hours=8))
            ),
        ),
        TemperatureReadResponse(
            sensor_name="lab-probe-2",
            id=2,
            value=Decimal("98.6"),
            unit=TemperatureUnit.F,
            recorded_at=datetime(2024, 6, 1, 12, 5, 0, tzinfo=timezone.utc),
        ),
    ]
