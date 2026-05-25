from alembic import command
from alembic.config import Config

from tests.fixtures.bootstrap import PROJECT_ROOT
from tests.fixtures.envswap import temp_environ


def run_migrations(database_url: str) -> None:
    with temp_environ({"DATABASE_URL": database_url}):
        alembic_cfg = Config(str(PROJECT_ROOT / "alembic.ini"))
        command.upgrade(alembic_cfg, "head")
