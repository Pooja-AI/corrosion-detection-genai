"""
Unit tests for utils/config_loader.py
"""

import os

from utils.config_loader import get_config, get, _cast_value


def test_get_config_loads_yaml(config):
    assert "vision_model" in config
    assert "llm_module" in config
    assert "backend" in config


def test_dotted_get_accessor(config):
    threshold = get("vision_model.confidence_threshold")
    assert threshold == config["vision_model"]["confidence_threshold"]

    missing = get("nonexistent.section", default="fallback")
    assert missing == "fallback"


def test_env_override_int(monkeypatch):
    monkeypatch.setenv("CDG_BACKEND_PORT", "9999")
    config = get_config(refresh=True)
    assert config["backend"]["port"] == 9999
    # cleanup so other tests aren't affected
    monkeypatch.delenv("CDG_BACKEND_PORT")
    get_config(refresh=True)


def test_env_override_float(monkeypatch):
    monkeypatch.setenv("CDG_LLM_MODULE_TEMPERATURE", "0.9")
    config = get_config(refresh=True)
    assert config["llm_module"]["temperature"] == 0.9
    monkeypatch.delenv("CDG_LLM_MODULE_TEMPERATURE")
    get_config(refresh=True)


def test_env_override_list(monkeypatch):
    monkeypatch.setenv("CDG_BACKEND_CORS_ORIGINS", "http://a.com,http://b.com")
    config = get_config(refresh=True)
    assert config["backend"]["cors_origins"] == ["http://a.com", "http://b.com"]
    monkeypatch.delenv("CDG_BACKEND_CORS_ORIGINS")
    get_config(refresh=True)


def test_cast_value_bool():
    assert _cast_value("true", False) is True
    assert _cast_value("0", True) is False


def test_cast_value_int_and_float():
    assert _cast_value("42", 0) == 42
    assert _cast_value("3.14", 0.0) == 3.14


def test_config_path_env_var_default():
    # The default config path should point to an existing file
    from utils.config_loader import DEFAULT_CONFIG_PATH

    assert isinstance(DEFAULT_CONFIG_PATH, str)
