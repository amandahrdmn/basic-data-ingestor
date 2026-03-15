from typing import Annotated

from fastapi import APIRouter, Body, status

from app.docs.temperature import (
    TEMPERATURE_CREATE_BODY_DESCRIPTION,
    TEMPERATURE_CREATE_BODY_OPENAPI_EXAMPLES,
    TEMPERATURE_CREATE_ROUTE_DESCRIPTION,
    TEMPERATURE_CREATE_ROUTE_SUMMARY,
    TEMPERATURE_CREATE_VALIDATION_ERROR_DESCRIPTION,
)
from app.schemas import TemperatureCreateRequest

router = APIRouter()


@router.get("/")
def read_root():
    return {"Hello": "World"}


@router.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}


@router.post(
    "/temperature",
    response_model=TemperatureCreateRequest,
    status_code=status.HTTP_201_CREATED,
    summary=TEMPERATURE_CREATE_ROUTE_SUMMARY,
    description=TEMPERATURE_CREATE_ROUTE_DESCRIPTION,
    responses={
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "description": TEMPERATURE_CREATE_VALIDATION_ERROR_DESCRIPTION
        }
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
) -> TemperatureCreateRequest:
    return payload
