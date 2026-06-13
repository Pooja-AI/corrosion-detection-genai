"""
Centralized configuration loader.

All dynamic values (paths, model settings, API hosts/ports, CORS origins,
LLM provider/model names, thresholds, etc.) live in `configs/config.yaml`.

This module:
  * loads the YAML config exactly once (cached),
  * allows environment variables to override individual config values
    (useful for Docker / CI / different deployment environments),
  * exposes a single `get_config()` accessor used across the whole project
    so nothing is hardcoded in application code.

Environment variable override convention
-----------------------------------------
Any config value can be overridden by setting an environment variable named
`CDG_<SECTION>_<KEY>` (uppercase, nested keys joined with `_`).

Examples:
    CDG_BACKEND_PORT=9000
    CDG_VISION_MODEL_DEVICE=cuda
    CDG_LLM_MODULE_MODEL_NAME=claude-opus-4-7
    CDG_LLM_MODULE_TEMPERATURE=0.5
"""

import os
import copy
from functools import lru_cache
from typing import Any, Dict

import yaml

DEFAULT_CONFIG_PATH = os.environ.get("CDG_CONFIG_PATH", "configs/config.yaml")
ENV_PREFIX = "CDG_"


def _cast_value(raw: str, original: Any) -> Any:
    """Cast an environment-variable string to match the type of the
    original config value (bool, int, float, list, or str)."""
    if isinstance(original, bool):
        return raw.lower() in ("1", "true", "yes", "on")
    if isinstance(original, int):
        try:
            return int(raw)
        except ValueError:
            return raw
    if isinstance(original, float):
        try:
            return float(raw)
        except ValueError:
            return raw
    if isinstance(original, list):
        return [item.strip() for item in raw.split(",") if item.strip()]
    return raw


def _apply_env_overrides(config: Dict[str, Any]) -> Dict[str, Any]:
    """Recursively apply CDG_<SECTION>_<KEY> environment overrides."""

    def walk(node: Dict[str, Any], prefix: str):
        for key, value in node.items():
            env_key = f"{prefix}_{key}".upper() if prefix else key.upper()
            if isinstance(value, dict):
                walk(value, env_key)
            else:
                full_env_key = f"{ENV_PREFIX}{env_key}"
                if full_env_key in os.environ:
                    node[key] = _cast_value(os.environ[full_env_key], value)

    walk(config, "")
    return config


@lru_cache(maxsize=None)
def _load_raw_config(config_path: str) -> Dict[str, Any]:
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path, "r") as f:
        config = yaml.safe_load(f) or {}

    return config


def get_config(config_path: str = None, refresh: bool = False) -> Dict[str, Any]:
    """
    Load (and cache) the project configuration, applying any environment
    variable overrides.

    Parameters
    ----------
    config_path : str, optional
        Path to the YAML config file. Defaults to `configs/config.yaml`
        (or the `CDG_CONFIG_PATH` environment variable if set).
    refresh : bool
        If True, bypass the cache and re-read the file from disk.

    Returns
    -------
    Dict[str, Any]
        The fully resolved configuration dictionary.
    """
    path = config_path or DEFAULT_CONFIG_PATH

    if refresh:
        _load_raw_config.cache_clear()

    raw = _load_raw_config(path)
    # Deep copy so callers can't mutate the cached dict, then apply env overrides
    config = _apply_env_overrides(copy.deepcopy(raw))
    return config


def get(path: str, default: Any = None, config_path: str = None) -> Any:
    """
    Convenience accessor for a dotted config path, e.g.:
        get("vision_model.confidence_threshold")
        get("backend.port", default=8000)
    """
    config = get_config(config_path)
    node = config
    for part in path.split("."):
        if isinstance(node, dict) and part in node:
            node = node[part]
        else:
            return default
    return node
