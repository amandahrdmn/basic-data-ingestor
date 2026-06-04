# Basic Data Ingestor

[![CI](https://github.com/amandahrdmn/basic-data-ingestor/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/amandahrdmn/basic-data-ingestor/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An in-progress FastAPI backend for ingesting, validating, storing and serving temperature readings, built to practise production-style API design, database migrations, error handling, automated testing and CI.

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
│   │   ├── create/
│   │   └── read/
│   ├── conversions/
│   ├── db/
│   ├── docs/
│   ├── enums/
│   ├── errors/
│   ├── fixtures/        # shared pytest fixtures
│   ├── integration/     # cross-fixture integration tests
│   ├── migrations/
│   ├── models/
│   ├── services/
│   │   └── store/
│   ├── test_fixtures/   # tests for the fixture helpers themselves
│   └── test_settings/   # tests for settings loading and safety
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

If you want to validate the full project before running the API, use:

```bash
make all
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

## What This Project Demonstrates

- FastAPI application structure with service-layer separation and shared schemas.
- Alembic-backed persistence with a single source of truth for migrations.
- Deterministic temperature conversion using fixed-point storage instead of floats.
- A rollback-isolated, migration-driven test database lifecycle for reliable local and CI runs.
- xdist-safe parallel testing with per-worker SQLite database files.
- Sanitized API error envelopes that avoid leaking internal details to clients.

### Routes

| Method | Path | Status | Notes |
| --- | --- | --- | --- |
| `GET` | `/` | `200` | Root hello-world response |
| `GET` | `/temperature` | `200` | Returns all temperature readings. Currently backed by demo data until the DB read route lands. |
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

The Makefile provides the same entrypoints used by CI, and each target accepts extra pytest flags via `PYTEST_ARGS`:

```bash
make test PYTEST_ARGS="-q tests/api/test_root_routes.py"
make test-serial PYTEST_ARGS="--junitxml=test-results-serial.xml"
```

### SQLite Test Scope (Current)

The current test harness is designed around file-backed SQLite databases. It does four things end to end: removes any stale test DB file, runs Alembic migrations to create a fresh schema, executes each test inside a rollback-backed transaction, and deletes the test DB file at teardown.

The safety rails are:

- If `DATABASE_URL` is unset, pytest defaults to `sqlite:///./test_readings.sqlite3`.
- If `DATABASE_URL` is the same SQLite database as the app default DB URL (`sqlite:///./readings.sqlite3`) after path normalization, pytest fails fast.
- If `PRODUCTION_DATABASE_URL` is set and `DATABASE_URL` points to that same database after normalization, pytest fails fast.
- If `PYTEST_XDIST_WORKER` is set, any file-backed SQLite test DB URL is suffixed per worker so parallel runs do not share the same file.
- Any other explicit `DATABASE_URL` value is allowed, so custom local test DBs still work.

If you later move this harness to PostgreSQL/MySQL, keep the same guarantees but swap file deletion for schema/database cleanup, and provision isolated databases or schemas per test run and per worker.

This scope is intentional: it keeps the current project concise while still demonstrating parallel-safe test bootstrapping, migration-driven setup, and per-test isolation.

CI test guards:

- CI asserts that `APP_ENV_FILE=.env.testing` is set and that `.env.testing` exists before tests run.
- CI enforces minimum app coverage with `--cov-fail-under=95`.
- CI runs an app startup smoke check (`from app.main import app`) before quality checks.
- CI runs tests in both modes: parallel (with coverage) and serial (`make test-serial`) for deterministic reproducibility checks.

Test naming convention:

- Name test modules by behavior, using `test_<behavior>.py` (for example, `test_database_url_safety.py`).
- This convention is enforced by a shared checker script in both pre-commit and CI.

## Architecture & Testing Strategy

- Application settings resolve from a single env-file-aware settings module (`app/settings.py`).

**Settings dynamism policy:**

- `DATABASE_URL` is always read dynamically via `get_database_url()`, so tests and runtime code can monkeypatch it and see changes immediately.
- All other settings (`APP_NAME`, `DEBUG`, `API_HOST`, `API_PORT`, etc.) are loaded once at import time and are frozen for the process lifetime. If you need to change these in tests, you must reload the module or refactor them to use getter functions.

This pattern is intentional: most settings are static for the app lifetime, but `DATABASE_URL` is dynamic to support test isolation and DB switching.

- The test suite bootstraps a disposable SQLite database from `.env.testing`, migrates it before tests run, and isolates each test inside a rollback-backed transaction.
- Parallel test runs are xdist-safe: file-backed SQLite URLs are worker-suffixed so workers never share the same database file.
- Error responses are normalized and sanitized through shared handlers, which keeps API output stable while avoiding leakage of internal exception details.

## Roadmap Snapshot

This list is ordered by current implementation priority, but the sequence may change if later dependencies or product considerations make a different order more practical.

### Delivered

- [x] Initial SQLite persistence foundation.
- [x] SQLAlchemy session/base and temperature model.
- [x] Alembic setup plus first migration.
- [x] DB/session/conversion/migration tests.
- [x] CI migration verification.
- [x] Packaging discovery fix and green CI.
- [x] Request/response schemas for temperature create/read.
- [x] Create endpoint with fixed-point write conversion and validation.
- [x] Service layer between routes and DB session logic.
- [x] Consistent API error response shape across endpoints.
- [x] Dependency cleanup and env config standardization.
- [x] Transactional/rollback behavior tests for write failures.
- [x] Endpoint-level tests for happy path + validation.
- [x] Test DB lifecycle flow implemented (stale DB cleanup, migration-first setup, per-test rollback isolation, teardown cleanup).
- [x] Parallel-testing behavior implemented and validated (xdist-safe worker DB isolation).

### Planned Next

- [ ] Add request-ID middleware (generate when missing and sanitize incoming header values).
- [ ] Add logging middleware to capture request/error context before client-facing sanitization.
- [ ] Add a health endpoint to verify DB connectivity.
- [ ] Add GET `/temperature/{id}` for individual readings.
- [ ] Add response schemas for list/summary.
- [ ] Update GET `/temperature` to read from the database.
- [ ] Add list endpoint with pagination and simple filters.
- [ ] Add summary endpoint with fixed-point-safe statistics.
- [ ] Review and tune DB indexes after list/summary query patterns are finalized.

### Final Polish

- [ ] Tighten quick-start/API flow and README narrative.
- [ ] Review commit history for logical feature slices.

### Definition Of Done

- [ ] All tests pass locally and in CI.
- [ ] Lint and type checks pass.
- [ ] Endpoints are documented and examples are verified.
- [ ] Migration up/down cycle remains green.
- [ ] Final reviewer pass is completed.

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

CI uses a five-job dependency graph:

- `quality-check`, `dependency-audit`, and `migration-verify` all run in parallel on every push/PR.
- `test-runs` (parallel with coverage + serial) runs only after both `quality-check` and `migration-verify` pass.
- `production-migrate` runs only after `test-runs` passes, and only on push to `main`/`master`.

`migration-verify` verifies migration compatibility on a disposable DB:
- `alembic upgrade head` → `alembic downgrade base`

`test-runs` runs the full test suite twice: once in the default parallel mode (with `--cov-fail-under=95`) and once serially via `make test-serial`.

`dependency-audit` runs `pip-audit` independently and does not gate `test-runs`.
- Production migration runs only on push to `main`/`master` and only after both `test-runs` and `dependency-audit` pass.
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
