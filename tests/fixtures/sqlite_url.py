from pathlib import Path
from urllib.parse import unquote


def _split_sqlite_url_remainder(remainder: str) -> tuple[str, str]:
    query_index = remainder.find("?")
    fragment_index = remainder.find("#")

    split_points = [index for index in (query_index, fragment_index) if index != -1]
    if not split_points:
        return remainder, ""

    split_at = min(split_points)
    return remainder[:split_at], remainder[split_at:]


def sqlite_path_from_url(database_url: str, project_root: Path) -> Path | None:
    prefix = "sqlite:///"
    if not database_url.startswith(prefix):
        return None

    remainder = database_url[len(prefix) :]
    path_part, _ = _split_sqlite_url_remainder(remainder)

    decoded_path = unquote(path_part)
    if decoded_path in (":memory:", ""):
        return None

    db_path = Path(decoded_path)
    if not db_path.is_absolute():
        db_path = project_root / db_path
    return db_path


def sqlite_resolved_path_from_url(database_url: str, project_root: Path) -> Path | None:
    db_path = sqlite_path_from_url(database_url, project_root)
    if db_path is None:
        return None
    # Always decode percent-encoded characters for equivalence
    decoded = Path(unquote(str(db_path)))
    return decoded.expanduser().resolve(strict=False)


def sqlite_urls_point_to_same_path(
    left_url: str,
    right_url: str,
    project_root: Path,
) -> bool:
    left_path = sqlite_resolved_path_from_url(left_url, project_root)
    right_path = sqlite_resolved_path_from_url(right_url, project_root)
    return left_path is not None and right_path is not None and left_path == right_path


def sqlite_worker_database_url(database_url: str, worker_id: str) -> str:
    prefix = "sqlite:///"
    if not database_url.startswith(prefix):
        return database_url

    remainder = database_url[len(prefix) :]
    path_part, suffix = _split_sqlite_url_remainder(remainder)
    if path_part in (":memory:", ""):
        return database_url

    db_path = Path(path_part)
    if db_path.stem.endswith(f"_{worker_id}"):
        return database_url

    worker_db_name = f"{db_path.stem}_{worker_id}{db_path.suffix}"
    worker_db_path = db_path.with_name(worker_db_name)

    return f"{prefix}{worker_db_path.as_posix()}{suffix}"
