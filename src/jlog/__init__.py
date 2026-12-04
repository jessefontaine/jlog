"""jlog: one-call logging setup on top of Python's standard ``logging`` module.

Call :func:`setup_logging` once at your program's entry point, then use
``logging.getLogger(__name__)`` everywhere as usual.
"""

from jlog._setup import setup_logging

__all__ = ["setup_logging"]
