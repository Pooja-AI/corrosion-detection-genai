"""
Shared pytest fixtures for the corrosion-detection-genai test suite.
"""

import os
import sys

import pytest
from PIL import Image

# Ensure the project root is importable when running `pytest` from anywhere
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from utils.config_loader import get_config  # noqa: E402


@pytest.fixture(scope="session")
def config():
    """Load the project's default configuration."""
    return get_config(os.path.join(PROJECT_ROOT, "configs", "config.yaml"))


@pytest.fixture
def sample_image():
    """Return a small in-memory RGB test image."""
    return Image.new("RGB", (320, 240), color=(120, 80, 40))


@pytest.fixture
def sample_image_file(tmp_path, sample_image):
    """Write a sample image to a temporary file and return its path."""
    path = tmp_path / "sample.jpg"
    sample_image.save(path)
    return str(path)


@pytest.fixture
def sample_detections():
    """A representative list of vision-model detection dicts."""
    return [
        {"bbox": [34, 56, 210, 340], "label": "moderate_corrosion", "confidence": 0.87},
        {"bbox": [400, 120, 540, 260], "label": "severe_corrosion", "confidence": 0.93},
    ]
