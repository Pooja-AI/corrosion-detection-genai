"""
Centralized logging configuration for the corrosion-detection-genai project.

Log level and log file path are read dynamically from
`configs/config.yaml` (section: `logging`), with environment-variable
overrides supported via `utils.config_loader`.
"""

import os
import sys
from loguru import logger

from utils.config_loader import get_config

_CONFIGURED = False


def get_logger(log_file: str = None, level: str = None, config_path: str = None):
    """
    Returns a configured loguru logger instance. Safe to call multiple times;
    configuration is only applied once.

    If `log_file` / `level` are not provided, they are read from the
    `logging` section of the config file.
    """
    global _CONFIGURED

    if not _CONFIGURED:
        config = get_config(config_path)
        logging_cfg = config.get("logging", {})

        log_file = log_file or logging_cfg.get("log_file", "logs/app.log")
        level = level or logging_cfg.get("level", "INFO")

        logger.remove()  # remove default handler

        # Console handler
        logger.add(
            sys.stderr,
            level=level,
            format=(
                "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
                "<level>{level: <8}</level> | "
                "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> "
                "- <level>{message}</level>"
            ),
        )

        # File handler
        log_dir = os.path.dirname(log_file)
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)

        logger.add(
            log_file,
            level=level,
            rotation="10 MB",
            retention="10 days",
            enqueue=True,
        )

        _CONFIGURED = True

    return logger


# Default shared logger instance
log = get_logger()
