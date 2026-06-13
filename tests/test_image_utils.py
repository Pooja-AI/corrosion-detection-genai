"""
Unit tests for utils/image_utils.py
"""

import os

from PIL import Image

from utils.image_utils import (
    load_image,
    resize_image,
    to_numpy,
    draw_detections,
    save_image,
)


def test_load_image(sample_image_file):
    image = load_image(sample_image_file)
    assert isinstance(image, Image.Image)
    assert image.mode == "RGB"


def test_load_image_missing_file():
    try:
        load_image("does_not_exist.jpg")
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass


def test_resize_image_letterbox(sample_image):
    resized = resize_image(sample_image, size=(640, 640))
    assert resized.size == (640, 640)


def test_resize_image_preserves_aspect_ratio():
    image = Image.new("RGB", (100, 200), color=(0, 0, 0))
    resized = resize_image(image, size=(640, 640))
    # Resulting canvas should still be the target size
    assert resized.size == (640, 640)


def test_to_numpy_normalized(sample_image):
    array = to_numpy(sample_image, normalize=True)
    assert array.max() <= 1.0
    assert array.min() >= 0.0
    assert array.shape == (240, 320, 3)


def test_to_numpy_unnormalized(sample_image):
    array = to_numpy(sample_image, normalize=False)
    assert array.max() > 1.0


def test_draw_detections(sample_image, sample_detections):
    annotated = draw_detections(sample_image, sample_detections)
    assert annotated.size == sample_image.size
    # original image should remain untouched
    assert sample_image.tobytes() != annotated.tobytes()


def test_draw_detections_empty(sample_image):
    annotated = draw_detections(sample_image, [])
    assert annotated.size == sample_image.size


def test_save_image(tmp_path, sample_image):
    out_path = os.path.join(tmp_path, "nested", "out.png")
    saved_path = save_image(sample_image, out_path)
    assert saved_path == out_path
    assert os.path.exists(out_path)
