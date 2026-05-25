# Fixture modules are registered here and auto-discovered by pytest.
# bootstrap.py is listed first; its module-level startup calls run at
# import time, before any fixtures or tests are collected.
pytest_plugins = [
    "tests.fixtures.bootstrap",
    "tests.fixtures.lifecycle",
    "tests.fixtures.database",
    "tests.fixtures.http_client",
    "tests.fixtures.dependencies",
    "tests.fixtures.concurrency",
    "tests.fixtures.settings",
]
