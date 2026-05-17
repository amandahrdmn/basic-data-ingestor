# Changelog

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
