"""
Preprocessing pipeline: load raw images, resize/normalize, and save
processed versions for downstream inference.
"""

import os
from typing import Tuple

from PIL import Image

from utils.image_utils import load_image, resize_image, save_image
from utils.logger import log


def preprocess_image(
    input_path: str,
    output_path: str,
    target_size: Tuple[int, int] = (640, 640),
) -> str:
    """
    Load an image, resize/letterbox it to `target_size`, and save the
    result to `output_path`.

    Returns the output path.
    """
    log.info(f"Preprocessing image: {input_path}")
    image = load_image(input_path)
    processed = resize_image(image, size=target_size)
    save_image(processed, output_path)
    log.info(f"Saved processed image to: {output_path}")
    return output_path


def preprocess_directory(
    input_dir: str,
    output_dir: str,
    target_size: Tuple[int, int] = (640, 640),
) -> list:
    """
    Preprocess every image in `input_dir` and save results to
    `output_dir`. Returns a list of output paths.
    """
    os.makedirs(output_dir, exist_ok=True)

    valid_ext = {".jpg", ".jpeg", ".png", ".bmp"}
    output_paths = []

    for filename in sorted(os.listdir(input_dir)):
        ext = os.path.splitext(filename)[1].lower()
        if ext not in valid_ext:
            continue

        input_path = os.path.join(input_dir, filename)
        output_path = os.path.join(output_dir, filename)

        preprocess_image(input_path, output_path, target_size=target_size)
        output_paths.append(output_path)

    log.info(f"Preprocessed {len(output_paths)} image(s) from {input_dir}")
    return output_paths


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Preprocess corrosion images")
    parser.add_argument("--input_dir", default="data/raw_images")
    parser.add_argument("--output_dir", default="data/processed")
    parser.add_argument("--size", type=int, nargs=2, default=[640, 640])
    args = parser.parse_args()

    preprocess_directory(args.input_dir, args.output_dir, tuple(args.size))
