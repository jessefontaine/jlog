import logging

import pytest

from jlog._setup import _resolve_level


def test_default_is_info():
    assert _resolve_level(None) == logging.INFO


@pytest.mark.parametrize("env_value", ["debug", "DEBUG", "10"])
def test_env_var_used_when_no_argument(monkeypatch, env_value):
    monkeypatch.setenv("LOG_LEVEL", env_value)
    assert _resolve_level(None) == logging.DEBUG


def test_argument_beats_env_var(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "debug")
    assert _resolve_level("ERROR") == logging.ERROR


def test_empty_env_var_falls_back_to_info(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "")
    assert _resolve_level(None) == logging.INFO


@pytest.mark.parametrize("value", ["warning", "WARNING", "Warning", "WARN", 30, "30"])
def test_equivalent_inputs_resolve_to_same_level(value):
    assert _resolve_level(value) == logging.WARNING


def test_custom_integer_level_passes_through():
    assert _resolve_level(25) == 25


def test_unknown_name_raises_and_lists_valid_names():
    with pytest.raises(ValueError, match="not a recognized log level") as excinfo:
        _resolve_level("loud")
    assert "DEBUG" in str(excinfo.value)


def test_unknown_name_from_env_var_raises(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "loud")
    with pytest.raises(ValueError):
        _resolve_level(None)


def test_negative_integer_raises():
    with pytest.raises(ValueError, match="non-negative"):
        _resolve_level(-1)


@pytest.mark.parametrize("value", [2.5, ["INFO"]])
def test_wrong_type_raises(value):
    with pytest.raises(TypeError):
        _resolve_level(value)
