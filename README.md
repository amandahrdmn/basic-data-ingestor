# Basic Data Ingestor

[![CI](https://github.com/amandahrdmn/basic-data-ingestor/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/amandahrdmn/basic-data-ingestor/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A FastAPI scaffold for ingesting and serving relational data.

## Reviewer Quick Path (60 seconds)

```bash
python -m venv .venv
source .venv/bin/activate
make install
make db-upgrade
make dev
```

Then open:
- API docs: http://localhost:8000/docs

## Project Structure

```
basic-data-ingestor/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── settings.py          # Centralised .env loading
│   ├── conversions/
│   │   ├── __init__.py
│   │   └── temperature.py   # Value/multiplier conversion helpers
│   ├── db/
│   │   ├── __init__.py
│   │   ├── models.py        # SQLAlchemy ORM models
│   │   └── session.py       # DB engine/session setup
│   ├── docs/
│   │   ├── __init__.py
│   │   ├── errors/
│   │   │   └── responses.py # Error response examples for OpenAPI
│   │   ├── examples.py      # Shared example values
│   │   └── temperature/
│   │       ├── create.py    # POST /temperature OpenAPI descriptions/examples
│   │       ├── model.py     # Shared field descriptions/examples
│   │       └── read.py      # GET /temperature OpenAPI descriptions/examples
│   ├── enums/
│   │   ├── __init__.py
│   │   └── temperature.py   # Shared enum definitions
│   ├── errors/
│   │   ├── __init__.py
│   │   ├── error_handlers.py  # FastAPI exception handlers
│   │   ├── errors.py          # Domain exception classes & ErrorResponse schema
│   │   ├── http_status_map.py # HTTP status → error envelope mapping
│   │   └── messages.py        # Shared user-facing error message strings
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── temperature.py   # Pydantic request/response schema models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── temperature.py   # Service methods for use by routes
│   │   └── utils.py         # Shared service utilities
│   └── api/
│       ├── __init__.py
│       └── routes.py        # API route definitions
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── api/
│   ├── conversions/
│   ├── db/
│   ├── docs/
│   ├── enums/
│   ├── errors/
│   ├── migrations/
│   ├── models/
│   ├── services/
│   └── settings/
├── .github/
│   └── workflows/
│       └── ci.yml           # CI/CD pipeline
├── migrations/
│   ├── env.py               # Alembic environment config
│   └── versions/            # Migration revisions
├── alembic.ini              # Alembic CLI config
├── pyproject.toml           # Project metadata and dependencies
├── Makefile                 # Development commands
└── README.md
```

## Requirements

- Python 3.11+
- pip or uv for package management

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/amandahrdmn/basic-data-ingestor.git
cd basic-data-ingestor

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
make install
# or: pip install -e .[dev]

# Create local environment config (single source of truth)
cp .env.example .env
cp .env.testing.example .env.testing

# Optional: customize values such as DATABASE_URL, API_HOST, and API_PORT
# in .env
```

### Running the API

```bash
# Apply DB migrations first
make db-upgrade

# Start API
make dev

# Optional shortcut: migrate + start dev server
make dev-auto
```

`make run`, `make dev`, and `make dev-auto` automatically load variables from `.env` when present.

The API will be available at:
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## API Quick Reference

For full schema details and interactive testing, use:
- OpenAPI docs: http://localhost:8000/docs
- OpenAPI schema JSON: http://localhost:8000/openapi.json

### Routes

| Method | Path | Status | Notes |
| --- | --- | --- | --- |
| `GET` | `/` | `200` | Root hello-world response |
| `GET` | `/items/{item_id}` | `200` | Optional `q` query param |
| `GET` | `/temperature` | `200` | Returns all temperature readings Note: The GET endpoint currently returns mock data. Real database reading will be implemented in v0.2. |
| `POST` | `/temperature` | `201` | Validates payload, stores, then returns the reading |
| `POST` | `/temperature` | `400` | Normalized client error envelope (non-allowlisted 4xx) |
| `POST` | `/temperature` | `401` | Allowlisted unauthorized error envelope |
| `POST` | `/temperature` | `403` | Allowlisted forbidden error envelope |
| `POST` | `/temperature` | `404` | Allowlisted not-found error envelope |
| `POST` | `/temperature` | `500` | Normalized server error envelope |
| `POST` | `/temperature` | `422` | Returned when payload validation fails |

### POST /temperature Contract

- Request payload is validated against `TemperatureCreateRequest`.
- Temperature values are converted to fixed-point integers (`value` + `multiplier`) and reconstructed as `Decimal` in responses to preserve precision and avoid float drift.
- Sensor names must be 1-128 characters. Empty strings are rejected. Whitespace is trimmed before validating and storing.
- Invalid values (NaN, Infinity) are rejected with HTTP 422.
- Response body is `TemperatureReadResponse` (includes DB `id` and Decimal `value`).
- `recorded_at` is normalized to UTC in both persistence and API response.
- If `recorded_at` is omitted or null, the server defaults to current UTC time.
- Error responses use the `ErrorResponse` envelope schema documented in OpenAPI.

### cURL Examples

```bash
# Root
curl -X GET "http://localhost:8000/"

# Items endpoint with query param
curl -X GET "http://localhost:8000/items/42?q=test"

# Temperature read endpoint
curl -X GET "http://localhost:8000/temperature"

# Temperature create (valid)
curl -X POST "http://localhost:8000/temperature" \
	-H "Content-Type: application/json" \
	-d '{
		"sensor_name": "lab-probe-1",
		"value": 25.3,
		"unit": "C",
		"recorded_at": "2026-03-15T12:00:00+00:00"
	}'

# Temperature create (invalid: naive timestamp -> 422)
curl -X POST "http://localhost:8000/temperature" \
	-H "Content-Type: application/json" \
	-d '{
		"sensor_name": "lab-probe-1",
		"value": 25.3,
		"unit": "C",
		"recorded_at": "2026-03-15T12:00:00"
	}'
```

## Development

### Quality Checks

```bash
# Run all quality checks and tests
make all

# Individual commands
make lint           # Run ruff linter
make format         # Format code with black
make format-check   # Check code formatting (CI mode)
make type           # Run mypy type checker
make test           # Run pytest
make clean          # Remove cache directories
```

### Pre-commit Hooks

```bash
# Install pre-commit hooks
pip install pre-commit
pre-commit install

# Run hooks manually
pre-commit run --all-files
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test
pytest tests/api/test_root_routes.py::test_read_root -v
```

Pytest automatically loads `.env.testing` via the test bootstrap and injects its values into the test process. If you need a different test config, set `APP_ENV_FILE` before running `pytest`.

Test bootstrap database safety behavior:

- If `DATABASE_URL` is unset, pytest defaults to `sqlite:///./test_readings.sqlite3`.
- If `DATABASE_URL` matches the app default DB URL (`sqlite:///./readings.sqlite3`), pytest fails fast.
- If `PRODUCTION_DATABASE_URL` is set and `DATABASE_URL` matches it, pytest fails fast.
- Any other explicit `DATABASE_URL` value is allowed, so custom local test DBs still work.

CI test guards:

- CI asserts that `APP_ENV_FILE=.env.testing` is set and that `.env.testing` exists before tests run.
- CI enforces minimum app coverage with `--cov-fail-under=95`.
- CI runs an app startup smoke check (`from app.main import app`) before quality checks.

Test naming convention:

- Name test modules by behavior, using `test_<behavior>.py` (for example, `test_database_url_safety.py`).
- This convention is enforced by a shared checker script in both pre-commit and CI.

### Database Migrations

```bash
# Apply migrations
make db-upgrade

# Roll back one migration
make db-downgrade

# Target a different env file, for example the test database
make db-upgrade ENV_FILE=.env.testing
```

`run`, `dev`, `dev-auto`, and the Alembic make targets all respect `ENV_FILE` and export `APP_ENV_FILE` so the selected env file is used consistently.

### Production Migration Automation

- CI first verifies migration compatibility on a disposable DB:
	- `alembic upgrade head` → `pytest -q` → `alembic downgrade base` → `alembic upgrade head`
- CI includes a required dependency vulnerability audit (`pip-audit`).
- Production migration runs only on push to `main`/`master` and only after verification passes.
- Set repository secret `PRODUCTION_DATABASE_URL` for the production migration job.
- If the secret is missing/empty, the production migration job fails fast.
- Production job does **not** auto-downgrade after failure (safer default for real data).

## Design Decisions & Tradeoffs

- Local development keeps migrations manual by default (`make db-upgrade`), to make migration behavior explicit.
- Optional local convenience command `make dev-auto` runs migration + dev server in one step.
- CI verifies migration compatibility on a disposable SQLite database before production migration runs.
- Production migration is fail-fast when `PRODUCTION_DATABASE_URL` is missing/empty.
- Production does not auto-downgrade after failed migration to avoid risky rollback on real data.
- Temperature measurements use fixed-point storage (`value` + `multiplier`) instead of floats to reduce precision drift and keep deterministic numeric behavior.
- Error Disclosure Policy: Error handling intentionally collapses most 4xx and 5xx exceptions into generic 400 and 500 responses to reduce information disclosure. A small allowlisted subset of status codes is preserved, but each still returns a sanitized, non-sensitive message.

### Error Response Policy

To reduce information disclosure from exception details, API error responses are sanitized.

- Allowlisted client statuses are preserved: `401`, `403`, and `404`.
- Other client errors (`4xx`) are normalized to `400 Bad Request`.
- Server errors (`5xx`) are normalized to `500 Internal Server Error`.
- Validation failures remain `422 Unprocessable Content`.
- Response details are generic by design; internal exception details should be logged server-side for debugging.
- An optional X-Request-ID header can be provided for request tracing.

Examples:

- `HTTPException(404, "record not found")` -> `404` with sanitized `NotFound` envelope.
- `HTTPException(409, "duplicate key")` -> `400` with sanitized `BadRequest` envelope.
- `HTTPException(502, "upstream timeout")` -> `500` with sanitized `InternalServerError` envelope.

## Schemas (Current)

- `TemperatureCreateRequest` - Create payload contract for `POST /temperature` (`sensor_name`, int or float `value`, `unit`, optional timezone-aware `recorded_at`)
- `TemperatureReadResponse` - Read response contract for `GET /temperature` and return response contract for `POST /temperature` (`sensor_name`, numeric `id`, Decimal `value`, `unit`, timezone-aware `recorded_at`)
- `TemperatureUnit` - Enum constraint for temperature units (`C`, `F`, `K`)

## Database

- Default database is local SQLite at `./readings.sqlite3`
- SQLite data persists across app restarts and terminal sessions as long as the same DB file path is used.
- Override with `DATABASE_URL` in `.env` (see `.env.example`)
- The app runtime and Alembic migrations both resolve `DATABASE_URL` from the same shared settings module.
- Tables are managed through Alembic migrations (`make db-upgrade`)
- Keep Alembic as the schema source of truth (avoid `Base.metadata.create_all`)
- For temperature readings, API logic can reconstruct decimals as `value / multiplier` when reading from the DB.

## Technologies

- **FastAPI** - Modern, fast web framework
- **Uvicorn** - ASGI server
- **Pytest** - Testing framework
- **Ruff** - Fast Python linter
- **Black** - Code formatter
- **MyPy** - Static type checker
- **Alembic** - Database migrations

## Contributing

This is a portfolio/learning project. Feel free to fork and adapt for your own use.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contact

Amanda Hardman - [GitHub Profile](https://github.com/amandahrdmn)

---
