import logging
import logging.config

import pytest

from jlog._setup import _build_config


def build(**overrides):
    """Call _build_config with defaults, overriding only what a test cares about."""
    args = {
        "level": logging.INFO,
        "log_file": None,
        "quiet": (),
        "max_bytes": 5_000_000,
        "backup_count": 3,
    }
    args.update(overrides)
    return _build_config(**args)


def test_without_file_only_console_handler():
    config = build()
    assert set(config["handlers"]) == {"console"}
    assert config["root"]["handlers"] == ["console"]


def test_with_file_adds_rotating_file_handler(tmp_path):
    log_file = tmp_path / "app.log"
    config = build(log_file=log_file, max_bytes=1234, backup_count=7)

    assert set(config["handlers"]) == {"console", "file"}
    assert config["root"]["handlers"] == ["console", "file"]

    file_handler = config["handlers"]["file"]
    assert file_handler["class"] == "logging.handlers.RotatingFileHandler"
    assert file_handler["filename"] == str(log_file)
    assert file_handler["maxBytes"] == 1234
    assert file_handler["backupCount"] == 7
    assert file_handler["level"] == logging.DEBUG


@pytest.mark.parametrize("level", [logging.DEBUG, logging.INFO, logging.ERROR])
def test_console_level_matches_argument(level):
    assert build(level=level)["handlers"]["console"]["level"] == level


def test_console_uses_rich():
    assert build()["handlers"]["console"]["()"] == "jlog._setup._rich_stderr_handler"


def test_root_is_debug_so_handlers_do_the_filtering():
    assert build(level=logging.ERROR)["root"]["level"] == logging.DEBUG


def test_quiet_loggers_set_to_warning():
    config = build(quiet=["urllib3", "matplotlib"])
    assert config["loggers"] == {
        "urllib3": {"level": "WARNING"},
        "matplotlib": {"level": "WARNING"},
    }


def test_no_quiet_loggers_by_default():
    assert build()["loggers"] == {}


def test_existing_loggers_not_disabled():
    assert build()["disable_existing_loggers"] is False


def test_every_handler_formatter_is_defined(tmp_path):
    config = build(log_file=tmp_path / "app.log")
    for handler in config["handlers"].values():
        assert handler["formatter"] in config["formatters"]


def test_build_config_touches_no_global_state(tmp_path):
    root = logging.getLogger()
    handlers_before = root.handlers[:]
    build(log_file=tmp_path / "app.log")
    assert root.handlers == handlers_before
    assert not (tmp_path / "app.log").exists()


@pytest.mark.parametrize("with_file", [False, True])
def test_config_is_accepted_by_dictconfig(tmp_path, with_file):
    # Catches typos in class paths, keys and constructor arguments.
    log_file = tmp_path / "app.log" if with_file else None
    logging.config.dictConfig(build(log_file=log_file, quiet=["noisy"]))
