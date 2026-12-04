import logging
import logging.handlers

import pytest
from rich.logging import RichHandler


@pytest.fixture(autouse=True)
def clean_logging(monkeypatch):
    """Isolate each test from global logging state and the user's environment.

    setup_logging() changes the root logger, which is global, so without this
    the tests would leak into each other and depend on their order.
    """
    # A LOG_LEVEL set in the developer's shell must not change test results.
    monkeypatch.delenv("LOG_LEVEL", raising=False)

    root = logging.getLogger()
    saved_level = root.level
    yield

    # Remove and close only the handlers jlog adds. pytest also puts its own
    # capture handlers on the root logger and manages them itself.
    for handler in root.handlers[:]:
        if isinstance(handler, (RichHandler, logging.handlers.RotatingFileHandler)):
            root.removeHandler(handler)
            handler.close()
    root.setLevel(saved_level)
