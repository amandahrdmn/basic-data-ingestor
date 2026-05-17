from __future__ import annotations

from typing import Any

from starlette import status

from app.docs.examples import EXAMPLE_REQUEST_ID
from app.enums import TemperatureUnit
from app.errors.errors import ErrorResponse
from app.errors.http_status_map import (
    CLIENT_ERROR_FALLBACK,
    HTTP_STATUS_MAP,
    SERVER_ERROR_FALLBACK,
)

_VALIDATION_ERROR_NAME = "ValidationError"
_TEMPERATURE_UNIT_OPTIONS = TemperatureUnit.options()

_ENUM_VALIDATION_ERROR_RESPONSE: dict[str, Any] = {
    "error": _VALIDATION_ERROR_NAME,
    "status_code": 422,
    "detail": [
        {
            "loc": ["body", "unit"],
            "msg": "Input should be "
            + " or ".join(f"'{u}'" for u in _TEMPERATURE_UNIT_OPTIONS),
            "type": "enum",
            "ctx": {"expected": ", ".join(f"'{u}'" for u in _TEMPERATURE_UNIT_OPTIONS)},
        }
    ],
    "request_id": EXAMPLE_REQUEST_ID,
}


def _error_response_doc(description: str) -> dict[str, Any]:
    return {"description": description, "model": ErrorResponse}


VALIDATION_ERROR_RESPONSE_DOC: dict[str, Any] = {
    **_error_response_doc(
        "Validation error for malformed or out-of-contract payload fields."
    ),
    "content": {
        "application/json": {
            "examples": {
                "validation_error": {
                    "summary": "Enum Validation error",
                    "value": _ENUM_VALIDATION_ERROR_RESPONSE,
                }
            }
        }
    },
}

_STATUS_RESPONSE_DOCS: dict[int, str] = {
    status.HTTP_401_UNAUTHORIZED: HTTP_STATUS_MAP[status.HTTP_401_UNAUTHORIZED].detail,
    status.HTTP_403_FORBIDDEN: HTTP_STATUS_MAP[status.HTTP_403_FORBIDDEN].detail,
    status.HTTP_404_NOT_FOUND: HTTP_STATUS_MAP[status.HTTP_404_NOT_FOUND].detail,
    status.HTTP_400_BAD_REQUEST: CLIENT_ERROR_FALLBACK.detail,
    status.HTTP_500_INTERNAL_SERVER_ERROR: SERVER_ERROR_FALLBACK.detail,
}

ERROR_RESPONSES: dict[int | str, dict[str, Any]] = {
    code: _error_response_doc(description)
    for code, description in _STATUS_RESPONSE_DOCS.items()
}
