"""
Main CLI entrypoint for the corrosion-detection-genai project.

Usage
-----
Run the full pipeline on a single image:
    python main.py --image data/raw_images/sample.jpg

Run the full pipeline on a directory of images:
    python main.py --image_dir data/raw_images --output_dir data/processed
"""

import argparse
import json
import os

from pipelines.inference_pipeline import InferencePipeline
from utils.config_loader import get_config
from utils.logger import log


def run_single(pipeline: InferencePipeline, image_path: str, output_dir: str = None):
    annotated_path = None
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        filename = os.path.basename(image_path)
        annotated_path = os.path.join(output_dir, f"annotated_{filename}")

    result = pipeline.run(image_path, save_annotated_to=annotated_path)
    return result


def main():
    parser = argparse.ArgumentParser(
        description="Corrosion Detection GenAI - end-to-end pipeline"
    )
    parser.add_argument("--image", help="Path to a single input image")
    parser.add_argument(
        "--image_dir", help="Path to a directory of input images"
    )
    parser.add_argument(
        "--output_dir",
        default="data/processed",
        help="Directory to save annotated images and JSON results",
    )
    parser.add_argument("--config", default="configs/config.yaml")

    args = parser.parse_args()

    if not args.image and not args.image_dir:
        parser.error("Provide either --image or --image_dir")

    config = get_config(args.config)
    pipeline = InferencePipeline(config=config)

    os.makedirs(args.output_dir, exist_ok=True)
    results = []

    if args.image:
        log.info(f"Processing single image: {args.image}")
        results.append(run_single(pipeline, args.image, args.output_dir))

    if args.image_dir:
        valid_ext = {".jpg", ".jpeg", ".png", ".bmp"}
        for filename in sorted(os.listdir(args.image_dir)):
            ext = os.path.splitext(filename)[1].lower()
            if ext not in valid_ext:
                continue
            image_path = os.path.join(args.image_dir, filename)
            log.info(f"Processing image: {image_path}")
            results.append(run_single(pipeline, image_path, args.output_dir))

    results_path = os.path.join(args.output_dir, "results.json")
    with open(results_path, "w") as f:
        json.dump(results, f, indent=2)

    log.info(f"Saved {len(results)} result(s) to {results_path}")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
