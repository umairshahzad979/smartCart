import logging

import pytest
from pydantic import ValidationError

from identity_service.config import Settings
from identity_service.main import create_app


def test_log_level_defaults_to_info(monkeypatch):
    monkeypatch.delenv("IDENTITY_LOG_LEVEL", raising=False)

    assert Settings().log_level == "INFO"


def test_log_level_is_read_from_the_environment(monkeypatch):
    monkeypatch.setenv("IDENTITY_LOG_LEVEL", "DEBUG")

    assert Settings().log_level == "DEBUG"


def test_variable_without_the_prefix_is_ignored(monkeypatch):
    monkeypatch.delenv("IDENTITY_LOG_LEVEL", raising=False)
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")

    assert Settings().log_level == "INFO"


@pytest.mark.parametrize("bad_level", ["LOUD", "CRITICAL", "info", ""])
def test_unsupported_log_level_is_rejected(monkeypatch, bad_level):
    monkeypatch.setenv("IDENTITY_LOG_LEVEL", bad_level)

    with pytest.raises(ValidationError) as error:
        Settings()

    message = str(error.value)
    assert "log_level" in message
    assert "'DEBUG', 'INFO', 'WARNING' or 'ERROR'" in message


def test_app_is_not_created_with_an_invalid_setting(monkeypatch):
    monkeypatch.setenv("IDENTITY_LOG_LEVEL", "LOUD")

    with pytest.raises(ValidationError):
        create_app()


@pytest.mark.parametrize(
    ("level", "debug_is_logged", "info_is_logged"),
    [("DEBUG", True, True), ("INFO", False, True), ("WARNING", False, False)],
)
def test_log_level_controls_what_the_service_logs(
    monkeypatch, level, debug_is_logged, info_is_logged
):
    monkeypatch.setenv("IDENTITY_LOG_LEVEL", level)

    create_app()

    # Any module in the service inherits the level from this parent logger.
    logger = logging.getLogger("identity_service.some_module")
    assert logger.isEnabledFor(logging.DEBUG) is debug_is_logged
    assert logger.isEnabledFor(logging.INFO) is info_is_logged
