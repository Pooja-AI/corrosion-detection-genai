"""
Image utility functions: loading, resizing, normalization, and annotation
drawing for corrosion detection.
"""

from typing import List, Dict, Tuple
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def load_image(path: str) -> Image.Image:
    """Load an image from disk and convert it to RGB."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Image not found: {path}")
    return Image.open(path).convert("RGB")


def resize_image(image: Image.Image, size: Tuple[int, int] = (640, 640)) -> Image.Image:
    """Resize an image to the given (width, height), preserving aspect ratio
    with letterboxing (padding) to avoid distortion."""
    target_w, target_h = size
    src_w, src_h = image.size

    scale = min(target_w / src_w, target_h / src_h)
    new_w, new_h = int(src_w * scale), int(src_h * scale)

    resized = image.resize((new_w, new_h), Image.BILINEAR)

    # Create padded canvas
    canvas = Image.new("RGB", (target_w, target_h), (114, 114, 114))
    paste_x = (target_w - new_w) // 2
    paste_y = (target_h - new_h) // 2
    canvas.paste(resized, (paste_x, paste_y))

    return canvas


def to_numpy(image: Image.Image, normalize: bool = True) -> np.ndarray:
    """Convert a PIL image to a numpy array, optionally normalized to [0, 1]."""
    array = np.array(image).astype(np.float32)
    if normalize:
        array /= 255.0
    return array


def draw_detections(image: Image.Image, detections: List[Dict]) -> Image.Image:
    """
    Draw bounding boxes and labels on a copy of the image.

    Each detection dict is expected to have:
        {
            "bbox": [x1, y1, x2, y2],
            "label": "moderate_corrosion",
            "confidence": 0.87
        }
    """
    annotated = image.copy()
    draw = ImageDraw.Draw(annotated)

    color_map = {
        "no_corrosion": (0, 200, 0),
        "mild_corrosion": (255, 200, 0),
        "moderate_corrosion": (255, 120, 0),
        "severe_corrosion": (220, 0, 0),
    }

    try:
        font = ImageFont.load_default()
    except Exception:
        font = None

    for det in detections:
        x1, y1, x2, y2 = det["bbox"]
        label = det.get("label", "unknown")
        conf = det.get("confidence", 0.0)
        color = color_map.get(label, (255, 255, 255))

        draw.rectangle([x1, y1, x2, y2], outline=color, width=3)
        text = f"{label} ({conf:.2f})"
        draw.text((x1 + 2, max(y1 - 12, 0)), text, fill=color, font=font)

    return annotated


def save_image(image: Image.Image, path: str) -> str:
    """Save a PIL image to disk, creating directories as needed."""
    out_dir = os.path.dirname(path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    image.save(path)
    return path
