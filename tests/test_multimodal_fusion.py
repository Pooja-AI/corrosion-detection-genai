"""
Unit tests for pipelines/multimodal_fusion.py
"""

from pipelines.multimodal_fusion import fuse_results


def test_fuse_results_structure(sample_detections):
    llm_report = {
        "report": "Sample inspection report",
        "risk_level": "Critical",
        "num_detections": len(sample_detections),
    }

    result = fuse_results("path/to/image.jpg", sample_detections, llm_report)

    assert result["image_path"] == "path/to/image.jpg"
    assert "timestamp" in result
    assert result["detections"] == sample_detections
    assert result["summary"]["num_detections"] == len(sample_detections)
    assert result["summary"]["risk_level"] == "Critical"
    assert result["inspection_report"] == "Sample inspection report"


def test_fuse_results_defaults_when_fields_missing():
    result = fuse_results("img.jpg", [], {})

    assert result["summary"]["num_detections"] == 0
    assert result["summary"]["risk_level"] == "Unknown"
    assert result["inspection_report"] == ""
