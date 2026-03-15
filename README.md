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
│   ├── enums/
│   │   ├── __init__.py
│   │   └── temperature.py   # Shared enum definitions
│   ├── docs/
│   │   ├── __init__.py
│   │   └── temperature.py   # Shared OpenAPI descriptions/examples
│   ├── conversions/
│   │   ├── __init__.py
│   │   └── temperature.py   # Value/multiplier conversion helpers
│   ├── db/
│   │   ├── __init__.py
│   │   ├── models.py        # SQLAlchemy ORM models
│   │   └── session.py       # DB engine/session setup
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── temperature.py   # Pydantic request/response schema models
│   └── api/
│       ├── __init__.py
│       └── routes.py        # API route definitions
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── test_root_routes.py
│   │   ├── test_schema_exports.py
│   │   └── test_temperature_routes.py
│   ├── conversions/
│   │   ├── __init__.py
│   │   ├── test_decimal_to_fixed_point.py
│   │   └── test_fixed_point_to_decimal.py
│   ├── db/
│   │   ├── __init__.py
│   │   └── test_session.py
│   ├── docs/
│   │   ├── __init__.py
│   │   └── test_openapi_docs.py
│   ├── enums/
│   │   ├── __init__.py
│   │   └── test_temperature_unit.py
│   └── migrations/
│       ├── __init__.py
│       └── test_alembic_lifecycle.py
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

# Optional: customize DB URL for this shell session
export DATABASE_URL=sqlite:///./my_readings.sqlite3

# Optional: persist the DB URL across terminal sessions (macOS zsh)
echo 'export DATABASE_URL=sqlite:///./my_readings.sqlite3' >> ~/.zshrc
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
| `GET` | `/temperature` | `200` | Returns all temperature readings |
| `POST` | `/temperature` | `201` | Validates payload and returns the validated payload |
| `POST` | `/temperature` | `422` | Returned when payload validation fails |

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

### Database Migrations

```bash
# Apply migrations
make db-upgrade

# Roll back one migration
make db-downgrade
```

### Production Migration Automation

- CI first verifies migration compatibility on a disposable DB:
	- `alembic upgrade head` → `pytest -q` → `alembic downgrade base` → `alembic upgrade head`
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

## Schemas (Current)

- `TemperatureCreateRequest` - Create payload contract for `POST /temperature` (`sensor_name`, numeric `value`, `unit`, optional timezone-aware `recorded_at`)
- `TemperatureReadResponse` - Read response contract for `GET /temperature` (`sensor_name`, numeric `id`, numeric `value`, `unit`, timezone-aware `recorded_at`)
- `TemperatureUnit` - Enum constraint for temperature units (`C`, `F`, `K`)

## Database

- Default database is local SQLite at `./readings.sqlite3`
- SQLite data persists across app restarts and terminal sessions as long as the same DB file path is used.
- The `export DATABASE_URL=...` command only sets the path for the current shell session; use a shell profile entry for persistence.
- Override with `DATABASE_URL` (see `.env.example`)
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