# jlog

> One-call logging setup on top of Python's standard `logging` module, shared across my projects.

## What it does

The standard `logging` module is easy to use but tedious to set up. jlog gives every project the same setup in one line: colored console output via [rich](https://github.com/Textualize/rich), an optional rotating log file, and a log level you can change with an environment variable. It configures the standard library and doesn't replace it, so all code keeps using plain `logging.getLogger(__name__)`.

## Quick start

```bash
git clone https://github.com/jessefontaine/jlog.git
cd jlog
uv sync
```

Requires [uv](https://docs.astral.sh/uv/).

## Usage

Add it to another project:

```bash
uv add git+https://github.com/jessefontaine/jlog
```

Then, once at the program's entry point:

```python
import logging
from jlog import setup_logging

setup_logging(level="INFO", log_file="logs/app.log")
log = logging.getLogger(__name__)

log.info("ready")
```

Set `LOG_LEVEL=DEBUG` in the environment to override the default level.

> **Status:** not implemented yet. The API above is the target. See [docs/implementation-guide.md](docs/implementation-guide.md).

## How it works

`setup_logging()` builds a `logging.config.dictConfig` dictionary, with a `RichHandler` for the console and a `RotatingFileHandler` for the optional file, and applies it to the root logger. Library code never calls it. Only applications do. See [docs/design-notes.md](docs/design-notes.md).

## Project status

Started 2026-12-04. Status: 🌱 early.

## AI assistance

Parts of this project were developed with AI assistance. See [AI-USE.md](AI-USE.md) for details.

## License

MIT. See [LICENSE](LICENSE).
