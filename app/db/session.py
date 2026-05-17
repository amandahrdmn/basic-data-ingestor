from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.settings import get_database_url as _get_database_url


def get_database_url() -> str:
    return _get_database_url()


def _is_sqlite(database_url: str) -> bool:
    return database_url.startswith("sqlite")


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    database_url = get_database_url()
    is_sqlite = _is_sqlite(database_url)
    connect_args = {"check_same_thread": False} if is_sqlite else {}
    return create_engine(
        database_url,
        connect_args=connect_args,
        pool_pre_ping=not is_sqlite,
    )


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    return sessionmaker(
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
        bind=get_engine(),
    )


def reset_db_runtime() -> None:
    global engine, SessionLocal

    # Dispose existing pooled connections before rebuilding runtime objects.
    if get_engine.cache_info().currsize > 0:
        get_engine().dispose()

    get_session_factory.cache_clear()
    get_engine.cache_clear()

    engine = get_engine()
    SessionLocal = get_session_factory()


engine = get_engine()
SessionLocal = get_session_factory()


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
