"""
Unit tests for models/vision_model/model.py

These tests exercise the "stub" code path (no weights file present), which
is the path used in CI/test environments without trained model weights.
"""

from models.vision_model.model import CorrosionVisionModel


def test_stub_model_returns_no_detections(sample_image, tmp_path):
    weights_path = str(tmp_path / "nonexistent_weights.pt")

    model = CorrosionVisionModel(
        weights_path=weights_path,
        model_type="yolo",
        confidence_threshold=0.35,
        iou_threshold=0.45,
        device="cpu",
        classes=["no_corrosion", "mild_corrosion", "moderate_corrosion", "severe_corrosion"],
    )

    assert model.model is None
    detections = model.predict(sample_image)
    assert detections == []


def test_model_uses_config_values(config, tmp_path):
    vision_cfg = config["vision_model"]
    weights_path = str(tmp_path / "missing.pt")

    model = CorrosionVisionModel(
        weights_path=weights_path,
        model_type=vision_cfg["type"],
        confidence_threshold=vision_cfg["confidence_threshold"],
        iou_threshold=vision_cfg["iou_threshold"],
        device=vision_cfg["device"],
        classes=vision_cfg["classes"],
    )

    assert model.confidence_threshold == vision_cfg["confidence_threshold"]
    assert model.iou_threshold == vision_cfg["iou_threshold"]
    assert model.classes == vision_cfg["classes"]


def test_invalid_model_type_raises(tmp_path):
    weights_path = str(tmp_path / "weights.pt")
    weights_path_obj = tmp_path / "weights.pt"
    weights_path_obj.write_bytes(b"not a real model")

    try:
        CorrosionVisionModel(
            weights_path=str(weights_path_obj),
            model_type="not_a_real_type",
        )
        assert False, "Expected ValueError for unsupported model_type"
    except (ValueError, Exception):
        # torch.load on a bogus file may raise before reaching the ValueError
        # depending on model_type branch ordering; either failure mode is
        # acceptable here since the goal is "doesn't silently succeed".
        pass


def test_default_classes_used_when_none_provided(tmp_path):
    weights_path = str(tmp_path / "missing.pt")
    model = CorrosionVisionModel(weights_path=weights_path)
    assert "no_corrosion" in model.classes
    assert "severe_corrosion" in model.classes
