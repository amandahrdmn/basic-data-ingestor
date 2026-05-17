from collections.abc import Awaitable, Callable
from typing import Any, cast

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette import status
from starlette.responses import Response

from app.errors.errors import ErrorResponse, TemperatureValidationException
from app.errors.http_status_map import (
    CLIENT_ERROR_FALLBACK,
    HTTP_STATUS_MAP,
    SERVER_ERROR_FALLBACK,
)
from app.errors.messages import (
    BASIC_EXCEPTION_MESSAGE,
)

RequestExceptionHandler = Callable[[Request, Exception], Response | Awaitable[Response]]


def _error_response(
    request: Request,
    *,
    error: str,
    status_code: int,
    detail: str | dict[str, Any] | list[dict[str, Any]] | None = None,
) -> JSONResponse:
    payload = ErrorResponse(
        error=error,
        status_code=status_code,
        detail=detail,
        request_id=request.headers.get("X-Request-ID"),
    )
    return JSONResponse(status_code=status_code, content=payload.model_dump())


async def validation_exception_handler(
    request: Request, exc: RequestValidationError | TemperatureValidationException
) -> JSONResponse:
    return _error_response(
        request,
        error="ValidationError",
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        detail=(
            [{k: v for k, v in e.items() if k != "url"} for e in exc.errors()]
            if isinstance(exc, RequestValidationError)
            else str(exc)
        ),
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    # if 404, 403 or 401, return specific status code,
    # otherwise return 400 for client errors and 500 for server errors

    # for detail, if 404, 403 or 401, return specific message,
    # otherwise return a generic message for client errors and server errors

    # NOTE: We intentionally do not include the original exception detail
    # in the response, as it may contain sensitive information. The fallback
    # messages are designed to be user-friendly while avoiding exposure of
    # internal details. Logging of the original exception (including its detail)
    # will be used to ensure that developers have the necessary information for
    # debugging without risking sensitive data exposure in API responses.
    if exc.status_code in HTTP_STATUS_MAP:
        error, detail = HTTP_STATUS_MAP[exc.status_code]
        status_code = exc.status_code
    elif 400 <= exc.status_code < 500:
        error, detail = CLIENT_ERROR_FALLBACK
        status_code = 400
    else:
        error, detail = SERVER_ERROR_FALLBACK
        status_code = 500

    return _error_response(
        request,
        error=error,
        status_code=status_code,
        detail=detail,
    )


async def exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return _error_response(
        request,
        error="InternalServerError",
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=BASIC_EXCEPTION_MESSAGE,
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(
        RequestValidationError,
        cast(RequestExceptionHandler, validation_exception_handler),
    )
    app.add_exception_handler(
        TemperatureValidationException,
        cast(RequestExceptionHandler, validation_exception_handler),
    )
    app.add_exception_handler(
        HTTPException,
        cast(RequestExceptionHandler, http_exception_handler),
    )
    app.add_exception_handler(Exception, exception_handler)
