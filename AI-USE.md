# AI Use Declaration

This document describes how AI tools were used in this project, so readers can judge the work accordingly.

**Last updated:** 2026-12-04

## Tools used

| Tool | Model / version | Used for |
| ---- | --------------- | -------- |
| Claude Code | Claude Opus 5.5 | Design discussion, project scaffolding, implementation guide |

## Extent of use

Tick what applies:

- [x] Ideation and project planning
- [x] Project scaffolding / boilerplate
- [ ] Writing core logic
- [ ] Debugging
- [x] Writing tests
- [ ] Writing documentation
- [x] Code review / refactoring

## Human contribution

The idea, the decisions, and the package logic.

## Review process

All AI-generated code was read, tested, and understood by me before being committed. I take responsibility for the code in this repository.

## Notes

Claude wrote the scaffold and the README. I wrote `_resolve_level`, `_build_config` and `setup_logging` in `src/jlog/_setup.py` with Claude's guidance. At my request, Claude fixed bugs in `_resolve_level` (the digit check was crashing on integers and rejecting level names). I cleaned up the imports, wrote the docstrings, and added the export in `__init__.py`.

At my request, Claude wrote the test suite (`tests/conftest.py`, `test_level.py`, `test_config.py`, `test_setup.py`). The tests found that RichHandler writes to stdout by default instead of stderr.
