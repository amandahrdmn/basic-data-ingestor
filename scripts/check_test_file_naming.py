from __future__ import annotations

from pathlib import Path


def is_allowed(path: Path) -> bool:
    # Shared fixture/plugin modules in tests/fixtures are support code, not test
    # modules, so they are exempt from test_<behavior>.py naming.
    if "fixtures" in path.parts and "tests" in path.parts:
        return True

    name = path.name
    if name in {"__init__.py", "conftest.py", "helpers.py"}:
        return True
    return name.startswith("test_")


def main() -> int:
    tests_dir = Path("tests")
    if not tests_dir.exists():
        print("No tests directory found; skipping naming check.")
        return 0

    violations: list[Path] = []

    for path in sorted(tests_dir.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        if not is_allowed(path):
            violations.append(path)

    if not violations:
        print("Test file naming check passed.")
        return 0

    print("Test file naming check failed. Unexpected test module names:")
    for path in violations:
        print(f"- {path.as_posix()}")

    print("Allowed names are: test_<behavior>.py, helpers.py, conftest.py, __init__.py")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
