from fastapi import APIRouter, status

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
)
def create_temperature(payload: TemperatureCreateRequest) -> TemperatureCreateRequest:
    return payload
