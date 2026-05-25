import os
from contextlib import contextmanager
from typing import Iterator, Mapping, Optional


def apply_environ(overrides: Optional[Mapping[str, Optional[str]]] = None) -> None:
    """
    Apply environment variable overrides without automatic restoration.

    Used when you want to persistently change environment variables.
    For temporary changes, use temp_environ() context manager instead.

    Args:
        overrides: Dict of env var names to values.
        If value is None, the variable is unset.
    """
    if overrides is None:
        return
    for k, v in overrides.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v


@contextmanager
def temp_environ(
    overrides: Optional[Mapping[str, Optional[str]]] = None,
) -> Iterator[None]:
    """
    Temporarily set or unset environment variables for the duration of the context.
    Restores the original environment after exit.

    Args:
        overrides: Dict of env var names to values.
        If value is None, the variable is unset.
    """
    if overrides is None:
        overrides = {}
    old_env = {k: os.environ.get(k) for k in overrides}
    try:
        apply_environ(overrides)
        yield
    finally:
        apply_environ(old_env)
