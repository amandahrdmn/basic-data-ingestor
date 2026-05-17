from unittest.mock import MagicMock

import pytest

from app.services.utils import _rollback_on_error


def test_rollback_on_error_rolls_back_and_reraises_on_exception() -> None:
    mock_session = MagicMock()

    with pytest.raises(ValueError):
        with _rollback_on_error(mock_session):
            raise ValueError("test error")

    mock_session.rollback.assert_called_once()


def test_rollback_on_error_does_not_rollback_on_success() -> None:
    mock_session = MagicMock()

    with _rollback_on_error(mock_session):
        pass

    mock_session.rollback.assert_not_called()
