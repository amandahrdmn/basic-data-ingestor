# Changelog

## 2026-05-25

### Changed
- Enabled parallel test execution by default via pytest-xdist (`-n auto`), with `make test-serial` for deterministic serial runs.
- Updated CI to run both parallel and serial test modes on every push/PR, and to publish JUnit + coverage artifacts.
- Split CI into focused jobs: `quality-check`, `migration-verify`, `test-runs`, `dependency-audit`, and `production-migrate`.
- Adopted a migration-first, rollback-isolated SQLite test lifecycle in bootstrap and fixture flow.
- Upgraded runtime dependencies to `fastapi[standard]==0.136.3`, `starlette>=1.0.1`, and `idna>=3.15`.

### Fixed
- Hardened pytest database safety checks to block SQLite URLs that resolve to app/production-equivalent paths (including relative/absolute aliasing, query/fragment variants, percent-encoding, and symlinked paths).
- Preserved primary setup/migration failures during lifecycle teardown while still performing safe cleanup/reset.
- Corrected rollback-isolation verification ordering so assertions run after DB teardown where applicable.
- Removed stale README route examples and synchronized the documented project/test structure with the current codebase.
- Ensured CI `quality-check` runs `alembic upgrade head` before `alembic check` so migration-state validation executes against an up-to-date schema.

### Refactored
- Extracted pytest bootstrap/lifecycle/client/settings/dependency utilities into dedicated modules under `tests/fixtures/`, wired through `pytest_plugins` in `tests/conftest.py`.
- Consolidated repetitive test assertions across modules using targeted parametrization and helper assertions while keeping behavior-specific scenarios explicit.
- Narrowed `app.db` public exports to stable API symbols (`Base`, `get_db`) and kept runtime internals in `app.db.session`.
- Normalized FastAPI status/response imports in error/docs modules and simplified repeated service error message construction.

### Added
- Added a `managed_test_db` session fixture to handle stale-file cleanup, migration-first schema setup, runtime reset, and teardown cleanup for SQLite test databases.
- Added a `db` function fixture that wraps each test in a rollback-backed transaction while preserving real commit behavior inside tests.
- Added a `run_migrations()` helper for safe Alembic execution with temporary `DATABASE_URL` overrides.
- Added an `isolated_concurrency_app` fixture and integration tests to verify DB state isolation across app instances/workers.
- Expanded fixture/lifecycle/settings safety coverage, including DB URL normalization/suffixing and migration env restoration.

### Added (config)
- Added explicit `pytest-xdist` dev dependency and set default pytest parallelism (`-n auto`) in test config.
- Added local coverage floor (`fail_under = 90`) in `[tool.coverage.report]`; CI continues to enforce `--cov-fail-under=95`.
- Added explicit runtime dependency declarations for directly imported packages (`pydantic`, `starlette`).

## 2026-05-17

### Changed
- `POST /temperature` now persists readings to the database and returns `TemperatureReadResponse` instead of echoing the request payload.
- `recorded_at` values are normalized to UTC for stored records and API responses.
- Temperature numeric persistence uses fixed-point storage (`value` + `multiplier`) with Decimal reconstruction in response models.
- Error handling now returns sanitized `ErrorResponse` envelopes with documented status normalization policy.
- CI test execution now enforces a minimum application coverage threshold (`--cov-fail-under=95`).
- Dependency versions were refreshed and pinned to address known vulnerability advisories surfaced by `pip-audit`.
- Black configuration now targets Python 3.11 explicitly to keep formatter checks consistent in local and CI runs.

### Added
- `.env.testing` support and test bootstrap safeguards to avoid falling back to the default app database URL during tests.
- OpenAPI documentation coverage for structured error response schemas.
- Dedicated settings safety tests for test database URL bootstrap behavior.
- CI guard checks that require `APP_ENV_FILE=.env.testing` and ensure `.env.testing` exists before test execution.
- A required CI dependency audit job (`pip-audit`) as part of the default quality gate.
