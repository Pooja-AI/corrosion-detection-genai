"""
End-to-end inference pipeline: load an image, run the vision model to
detect corrosion, then run the LLM module to generate an inspection
report. Combines results via the multimodal fusion module.

All model paths, thresholds, and LLM settings are read dynamically from
`configs/config.yaml` (via `utils.config_loader`), so nothing here is
hardcoded.
"""

from typing import Dict

from models.vision_model.model import CorrosionVisionModel
from models.llm_module.llm_reasoning import CorrosionLLMReasoner
from pipelines.multimodal_fusion import fuse_results
from utils.image_utils import load_image, resize_image, draw_detections, save_image
from utils.config_loader import get_config
from utils.logger import log


# Backwards-compatible alias used by main.py / app/backend/main.py
def load_config(config_path: str = "configs/config.yaml") -> dict:
    return get_config(config_path)


class InferencePipeline:
    """High-level pipeline that ties together the vision model and the
    LLM reasoning module. All configuration values are injected
    dynamically from the resolved config dict."""

    def __init__(self, config: Dict = None, config_path: str = "configs/config.yaml"):
        self.config = config or get_config(config_path)

        vision_cfg = self.config["vision_model"]
        llm_cfg = self.config["llm_module"]

        self.vision_model = CorrosionVisionModel(
            weights_path=vision_cfg["weights_path"],
            model_type=vision_cfg["type"],
            confidence_threshold=vision_cfg["confidence_threshold"],
            iou_threshold=vision_cfg["iou_threshold"],
            device=vision_cfg["device"],
            classes=vision_cfg["classes"],
        )

        self.llm_reasoner = CorrosionLLMReasoner(
            provider=llm_cfg["provider"],
            model_name=llm_cfg["model_name"],
            system_prompt=llm_cfg["system_prompt"],
            temperature=llm_cfg["temperature"],
            max_tokens=llm_cfg["max_tokens"],
        )

        image_size = vision_cfg["image_size"]
        self.image_size = (
            tuple(image_size) if isinstance(image_size, (list, tuple)) else (image_size, image_size)
        )

    def run(self, image_path: str, save_annotated_to: str = None) -> Dict:
        """
        Run the full pipeline on a single image.

        Returns a dict combining vision detections and the LLM-generated
        inspection report.
        """
        log.info(f"Running inference pipeline on: {image_path}")

        image = load_image(image_path)
        resized = resize_image(image, size=self.image_size)

        detections = self.vision_model.predict(resized)
        log.info(f"Vision model produced {len(detections)} detection(s)")

        report = self.llm_reasoner.generate_report(detections)
        log.info(f"LLM risk level: {report['risk_level']}")

        result = fuse_results(image_path, detections, report)

        if save_annotated_to:
            annotated = draw_detections(resized, detections)
            save_image(annotated, save_annotated_to)
            result["annotated_image_path"] = save_annotated_to

        return result


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Run corrosion detection inference")
    parser.add_argument("--image", required=True, help="Path to input image")
    parser.add_argument("--config", default="configs/config.yaml")
    parser.add_argument(
        "--annotated_out",
        default=None,
        help="Optional path to save the annotated image",
    )
    args = parser.parse_args()

    pipeline = InferencePipeline(config_path=args.config)
    output = pipeline.run(args.image, save_annotated_to=args.annotated_out)

    print(json.dumps(output, indent=2))
