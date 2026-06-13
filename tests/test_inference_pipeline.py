"""
Unit tests for pipelines/inference_pipeline.py
"""

import os

import pytest

from pipelines.inference_pipeline import InferencePipeline


@pytest.fixture
def pipeline(config, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    return InferencePipeline(config=config)


def test_pipeline_run_returns_expected_keys(pipeline, sample_image_file):
    result = pipeline.run(sample_image_file)

    assert "image_path" in result
    assert "timestamp" in result
    assert "detections" in result
    assert "summary" in result
    assert "inspection_report" in result

    assert result["image_path"] == sample_image_file


def test_pipeline_run_with_annotated_output(pipeline, sample_image_file, tmp_path):
    annotated_path = str(tmp_path / "annotated.jpg")

    result = pipeline.run(sample_image_file, save_annotated_to=annotated_path)

    assert result["annotated_image_path"] == annotated_path
    assert os.path.exists(annotated_path)


def test_pipeline_image_size_from_config(pipeline, config):
    image_size = config["vision_model"]["image_size"]
    expected = (
        tuple(image_size) if isinstance(image_size, (list, tuple)) else (image_size, image_size)
    )
    assert pipeline.image_size == expected
