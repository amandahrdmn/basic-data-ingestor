# Basic Data Ingestor

[![CI](https://github.com/amandahrdmn/basic-data-ingestor/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/amandahrdmn/basic-data-ingestor/actions/workflows/ci.yml)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/release/python-3110/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A FastAPI scaffold for ingesting and serving relational data.

## Project Structure

```
basic-data-ingestor/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   └── api/
│       ├── __init__.py
│       └── routes.py        # API route definitions
├── tests/
│   ├── __init__.py
│   └── test_main.py         # Test suite
├── .github/
│   └── workflows/
│       └── ci.yml           # CI/CD pipeline
├── pyproject.toml           # Project metadata and dependencies
├── requirements.txt         # Pip requirements file
├── Makefile                 # Development commands
└── README.md
```

## Requirements

- Python 3.11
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
```

### Running the API

```bash
uvicorn app.main:app --reload
```

The API will be available at:
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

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
pytest tests/test_main.py::test_read_root -v
```

## API Endpoints

- `GET /` - Root endpoint returning hello world
- `GET /items/{item_id}` - Example item endpoint with query parameters

## Technologies

- **FastAPI** - Modern, fast web framework
- **Uvicorn** - ASGI server
- **Pytest** - Testing framework
- **Ruff** - Fast Python linter
- **Black** - Code formatter
- **MyPy** - Static type checker

## Contributing

This is a portfolio/learning project. Feel free to fork and adapt for your own use.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contact

Amanda Hardman - [GitHub Profile](https://github.com/amandahrdmn)

---