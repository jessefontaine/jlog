"""Tests for setup_logging().

pytest's caplog can't be used here: dictConfig removes every handler on the
root logger, including caplog's. These tests inspect the root logger's
handlers, read the log file back, or capture stderr instead.
"""

import logging
import logging.handlers
import subprocess
import sys

import pytest
from rich.logging import RichHandler

from jlog import setup_logging


def handlers_of(kind):
    return [h for h in logging.getLogger().handlers if isinstance(h, kind)]


def test_adds_one_rich_handler_and_no_file_handler():
    setup_logging()
    assert len(handlers_of(RichHandler)) == 1
    assert handlers_of(logging.handlers.RotatingFileHandler) == []


def test_calling_twice_does_not_duplicate_handlers(tmp_path):
    log_file = tmp_path / "app.log"
    setup_logging(log_file=log_file)
    setup_logging(log_file=log_file)
    assert len(handlers_of(RichHandler)) == 1
    assert len(handlers_of(logging.handlers.RotatingFileHandler)) == 1


def test_calling_twice_does_not_duplicate_lines(tmp_path):
    log_file = tmp_path / "app.log"
    setup_logging(log_file=log_file)
    setup_logging(log_file=log_file)
    logging.getLogger("jlog-test").info("once")
    assert log_file.read_text().count("once") == 1


@pytest.mark.parametrize("as_str", [False, True])
def test_creates_missing_folders_and_writes_debug_to_file(tmp_path, as_str):
    log_file = tmp_path / "logs" / "nested" / "app.log"
    setup_logging(level="INFO", log_file=str(log_file) if as_str else log_file)

    logging.getLogger("jlog-test").debug("debug-message")

    assert log_file.exists()
    content = log_file.read_text()
    assert "debug-message" in content
    assert "DEBUG" in content
    assert "jlog-test" in content


def test_console_respects_level(capfd):
    setup_logging(level="INFO")
    log = logging.getLogger("jlog-test")
    log.debug("hidden-message")
    log.info("shown-message")

    err = capfd.readouterr().err
    assert "shown-message" in err
    assert "hidden-message" not in err


def test_console_writes_to_stderr_not_stdout(capfd):
    setup_logging()
    logging.getLogger("jlog-test").warning("where-am-i")
    captured = capfd.readouterr()
    assert "where-am-i" in captured.err
    assert "where-am-i" not in captured.out


def test_env_var_sets_console_level(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "debug")
    setup_logging()
    assert handlers_of(RichHandler)[0].level == logging.DEBUG


def test_argument_beats_env_var(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "debug")
    setup_logging(level="ERROR")
    assert handlers_of(RichHandler)[0].level == logging.ERROR


def test_logger_created_before_setup_still_works(tmp_path):
    early = logging.getLogger("jlog-test.early")
    log_file = tmp_path / "app.log"
    setup_logging(log_file=log_file)

    early.info("early-message")

    assert not early.disabled
    assert "early-message" in log_file.read_text()


def test_quiet_loggers_only_emit_warnings(tmp_path):
    log_file = tmp_path / "app.log"
    setup_logging(log_file=log_file, quiet=["jlog-test.noisy"])
    noisy = logging.getLogger("jlog-test.noisy")

    noisy.info("noisy-info")
    noisy.warning("noisy-warning")

    content = log_file.read_text()
    assert "noisy-info" not in content
    assert "noisy-warning" in content


def test_log_file_rotates(tmp_path):
    log_file = tmp_path / "app.log"
    setup_logging(log_file=log_file, max_bytes=500, backup_count=2)
    log = logging.getLogger("jlog-test")

    for i in range(100):
        log.info("line %d with some padding to fill the file", i)

    files = sorted(p.name for p in tmp_path.iterdir())
    assert files == ["app.log", "app.log.1", "app.log.2"]


def test_invalid_level_raises_before_changing_anything():
    root = logging.getLogger()
    handlers_before = root.handlers[:]
    with pytest.raises(ValueError):
        setup_logging(level="loud")
    assert root.handlers == handlers_before


def test_import_has_no_side_effects():
    # A fresh interpreter, because jlog is already imported in this one.
    code = "import logging, jlog; print(len(logging.getLogger().handlers))"
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    )
    assert result.stdout.strip() == "0"
