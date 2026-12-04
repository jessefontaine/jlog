import logging
import logging.config
import os
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.logging import RichHandler


def _rich_stderr_handler(**kwargs: Any) -> RichHandler:
    return RichHandler(console=Console(stderr=True), **kwargs)


def _resolve_level(level: str | int | None) -> int:
    """Turn a level name, number or None into a logging level number.

    Precedence: the ``level`` argument, then the ``LOG_LEVEL`` environment
    variable, then INFO.
    """
    if level is None:
        level = os.environ.get("LOG_LEVEL") or "INFO"

    # a numeric string (e.g. LOG_LEVEL=10) is converted to an int
    if isinstance(level, str) and level.isdigit():
        level = int(level)

    # accepted logging strings are CRITICAL --> NOTSET.
    if isinstance(level, str):
        val = logging.getLevelNamesMapping().get(level.upper())
        if val is None:
            raise ValueError(
                f"level `{level}` is not a recognized log level. "
                f"Recognized levels: {', '.join(logging.getLevelNamesMapping())}"
            )
        else:
            return val

    # integers are returned as is if they are non-negative
    elif isinstance(level, int):
        if level < 0:
            raise ValueError(
                f"level `{level}` is outside of recognized bounds. "
                "Only non-negative integers accepted."
            )
        else:
            return level

    else:
        raise TypeError(
            f"Unexpected level type. Expected type int or str, got {type(level)}."
        )


def _build_config(
    level: int,
    log_file: Path | None,
    quiet: Iterable[str],
    max_bytes: int,
    backup_count: int,
) -> dict[str, Any]:
    """Build the ``logging.config.dictConfig`` dictionary. Touches no global state."""
    handlers = {
        "console": {
            "()": "jlog._setup._rich_stderr_handler",
            "level": level,
            "formatter": "console",
            "rich_tracebacks": True,
        },
    }
    if log_file is not None:
        handlers["file"] = {
            "class": "logging.handlers.RotatingFileHandler",
            "level": logging.DEBUG,
            "formatter": "file",
            "filename": str(log_file),
            "maxBytes": max_bytes,
            "backupCount": backup_count,
            "encoding": "utf-8",
        }

    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "console": {"format": "%(message)s", "datefmt": "[%X]"},
            "file": {
                "format": "%(asctime)s %(levelname)-8s %(name)s: %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
        },
        "handlers": handlers,
        "loggers": {name: {"level": "WARNING"} for name in quiet},
        "root": {
            # Always DEBUG on purpose: the handlers do the filtering, so the file
            # gets DEBUG even when the console is at INFO. Without a file, debug
            # records are built and then dropped by the console, which is cheap.
            "level": logging.DEBUG,
            "handlers": list(handlers),
        },
    }


def setup_logging(
    level: str | int | None = None,
    log_file: str | os.PathLike[str] | None = None,
    *,
    quiet: Iterable[str] = (),
    max_bytes: int = 5_000_000,
    backup_count: int = 3,
) -> None:
    """Configure the root logger: a rich console handler and an optional log file.

    Call this once, from an application's entry point. Library code should
    never call it; it should only use ``logging.getLogger(__name__)``.

    Parameters
    ----------
    level : str, int or None, optional
        Console level, as a name (``"debug"``, ``"INFO"``) or a number. If None,
        the ``LOG_LEVEL`` environment variable is used, then INFO.
    log_file : str or os.PathLike, optional
        If given, also log everything from DEBUG up to this file, rotating it
        by size. Missing parent folders are created.
    quiet : iterable of str, optional
        Names of noisy loggers (e.g. ``"urllib3"``) to raise to WARNING.
    max_bytes : int, optional
        Size at which the log file is rotated.
    backup_count : int, optional
        Number of rotated log files to keep.

    Raises
    ------
    ValueError
        If the level name is not recognized, or the level number is negative.

    Notes
    -----
    Replaces every handler on the root logger, so calling it again is safe and
    does not duplicate output.

    Examples
    --------
    >>> import logging
    >>> from jlog import setup_logging
    >>> setup_logging(level="INFO", log_file="logs/app.log")
    >>> logging.getLogger(__name__).info("ready")
    """
    resolved: int = _resolve_level(level)

    path = Path(log_file) if log_file is not None else None
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)

    logging.config.dictConfig(
        _build_config(resolved, path, quiet, max_bytes, backup_count)
    )
