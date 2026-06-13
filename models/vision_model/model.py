"""
Vision model wrapper for corrosion detection.

Supports a YOLO-based detector (via the `ultralytics` package) as well as a
simple fallback CNN classifier. The model returns a list of detection dicts
with bounding boxes, labels, and confidence scores.
"""

import os
from typing import List, Dict, Optional

from PIL import Image


class CorrosionVisionModel:
    """
    Wrapper around a corrosion-detection computer-vision model.

    Parameters
    ----------
    weights_path : str
        Path to the model weights file (e.g., a YOLO .pt file).
    model_type : str
        One of "yolo", "cnn", "vit".
    confidence_threshold : float
        Minimum confidence score for a detection to be kept.
    iou_threshold : float
        IoU threshold used for non-max suppression (YOLO only).
    device : str
        "cpu", "cuda", or "mps".
    classes : Optional[List[str]]
        Ordered list of class names corresponding to model output indices.
    """

    def __init__(
        self,
        weights_path: str,
        model_type: str = "yolo",
        confidence_threshold: float = 0.35,
        iou_threshold: float = 0.45,
        device: str = "cpu",
        classes: Optional[List[str]] = None,
    ):
        self.weights_path = weights_path
        self.model_type = model_type.lower()
        self.confidence_threshold = confidence_threshold
        self.iou_threshold = iou_threshold
        self.device = device
        self.classes = classes or [
            "no_corrosion",
            "mild_corrosion",
            "moderate_corrosion",
            "severe_corrosion",
        ]

        self.model = None
        self._load_model()

    def _load_model(self):
        """Load the underlying model. Falls back to a stub model if the
        weights file is not found, so the pipeline remains runnable
        end-to-end before training is complete."""
        if not os.path.exists(self.weights_path):
            print(
                f"[CorrosionVisionModel] WARNING: weights not found at "
                f"'{self.weights_path}'. Using a stub model that returns "
                f"no detections until real weights are provided."
            )
            self.model = None
            return

        if self.model_type == "yolo":
            try:
                from ultralytics import YOLO

                self.model = YOLO(self.weights_path)
            except ImportError as e:
                raise ImportError(
                    "ultralytics is required for YOLO models. "
                    "Install it with `pip install ultralytics`."
                ) from e
        elif self.model_type in ("cnn", "vit"):
            import torch

            self.model = torch.load(self.weights_path, map_location=self.device)
            self.model.eval()
        else:
            raise ValueError(f"Unsupported model_type: {self.model_type}")

    def predict(self, image: Image.Image) -> List[Dict]:
        """
        Run inference on a single image.

        Returns
        -------
        List[Dict]
            A list of detections, each formatted as:
                {
                    "bbox": [x1, y1, x2, y2],
                    "label": "moderate_corrosion",
                    "confidence": 0.87
                }
        """
        if self.model is None:
            # Stub behaviour: no detections (model weights not yet trained)
            return []

        if self.model_type == "yolo":
            return self._predict_yolo(image)

        return self._predict_cnn(image)

    def _predict_yolo(self, image: Image.Image) -> List[Dict]:
        results = self.model.predict(
            source=image,
            conf=self.confidence_threshold,
            iou=self.iou_threshold,
            device=self.device,
            verbose=False,
        )

        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue
            for box in boxes:
                xyxy = box.xyxy[0].tolist()
                cls_idx = int(box.cls[0].item())
                conf = float(box.conf[0].item())
                label = (
                    self.classes[cls_idx]
                    if cls_idx < len(self.classes)
                    else f"class_{cls_idx}"
                )
                detections.append(
                    {
                        "bbox": [round(v, 2) for v in xyxy],
                        "label": label,
                        "confidence": round(conf, 4),
                    }
                )
        return detections

    def _predict_cnn(self, image: Image.Image) -> List[Dict]:
        """Whole-image classification fallback for CNN/ViT models.
        Returns a single 'detection' covering the whole image."""
        import torch
        from torchvision import transforms

        transform = transforms.Compose(
            [
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(
                    mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]
                ),
            ]
        )

        tensor = transform(image).unsqueeze(0).to(self.device)

        with torch.no_grad():
            logits = self.model(tensor)
            probs = torch.softmax(logits, dim=1)[0]
            conf, idx = torch.max(probs, dim=0)

        conf_val = float(conf.item())
        if conf_val < self.confidence_threshold:
            return []

        label = (
            self.classes[idx.item()]
            if idx.item() < len(self.classes)
            else f"class_{idx.item()}"
        )

        w, h = image.size
        return [
            {
                "bbox": [0, 0, w, h],
                "label": label,
                "confidence": round(conf_val, 4),
            }
        ]
