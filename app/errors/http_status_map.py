from collections import namedtuple

from starlette import status

# Each entry maps an HTTP status code to an (error, detail) tuple.
# Add new specific status codes here as a one-liner — no changes needed
# in the handler itself.

HTTPErrorInfo = namedtuple("HTTPErrorInfo", ["error", "detail"])

HTTP_STATUS_MAP: dict[int, HTTPErrorInfo] = {
    status.HTTP_404_NOT_FOUND: HTTPErrorInfo("NotFound", "Resource not found."),
    status.HTTP_403_FORBIDDEN: HTTPErrorInfo("Forbidden", "Forbidden"),
    status.HTTP_401_UNAUTHORIZED: HTTPErrorInfo("Unauthorized", "Unauthorized"),
}

CLIENT_ERROR_FALLBACK = HTTPErrorInfo(
    "BadRequest",
    "A client error occurred. Please check your request and try again.",
)
SERVER_ERROR_FALLBACK = HTTPErrorInfo(
    "InternalServerError",
    "An unexpected error occurred. Please try again later.",
)
