.PHONY: install lint format format-check type test test-cov quality all clean run dev pre-commit help

help:
	@echo "Available targets:"
	@echo "  install       - Install package with dev dependencies"
	@echo "  lint          - Run ruff linter"
	@echo "  format        - Format code with black"
	@echo "  format-check  - Check code formatting with black"
	@echo "  type          - Run mypy type checker"
	@echo "  test          - Run pytest"
	@echo "  test-cov      - Run pytest with coverage report"
	@echo "  quality       - Run all quality checks (lint + format-check + type)"
	@echo "  all           - Run quality checks and tests"
	@echo "  run           - Run the FastAPI server"
	@echo "  dev           - Run the FastAPI server in development mode"
	@echo "  pre-commit    - Install and run pre-commit hooks"
	@echo "  clean         - Remove cache directories"

install:
	pip install -e .[dev]

lint:
	ruff check .

format:
	black .

format-check:
	black --check .

type:
	mypy app tests

test:
	pytest -q

test-cov:
	pytest --cov=app --cov-report=html --cov-report=term
	@echo "Coverage report generated in htmlcov/index.html"

quality: lint format-check type

all: quality test

run:
	uvicorn app.main:app --host 0.0.0.0 --port 8000

dev:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pre-commit:
	pre-commit install
	pre-commit run --all-files

clean:
	find . -type d -name '__pycache__' -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name '.pytest_cache' -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name '.mypy_cache' -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name '.ruff_cache' -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name 'htmlcov' -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name '*.egg-info' -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name '*.pyc' -delete 2>/dev/null || true
	find . -type f -name '*.pyo' -delete 2>/dev/null || true
	find . -type f -name '.coverage' -delete 2>/dev/null || true
	@echo "Cleanup complete!"
