"""
Unit tests for utils/text_utils.py
"""

from utils.text_utils import (
    detections_to_text,
    build_inspection_prompt,
    clean_llm_output,
    severity_to_risk_level,
)


def test_detections_to_text_empty():
    text = detections_to_text([])
    assert "No corrosion regions" in text


def test_detections_to_text_with_detections(sample_detections):
    text = detections_to_text(sample_detections)
    assert "Detected 2 region(s)" in text
    assert "moderate corrosion" in text
    assert "severe corrosion" in text
    assert "87.00%" in text


def test_build_inspection_prompt_contains_sections(sample_detections):
    detections_text = detections_to_text(sample_detections)
    prompt = build_inspection_prompt(detections_text)

    assert "1. Summary" in prompt
    assert "2. Severity Assessment" in prompt
    assert "3. Risk Level" in prompt
    assert "4. Recommended Actions" in prompt
    assert detections_text in prompt


def test_build_inspection_prompt_with_extra_context(sample_detections):
    detections_text = detections_to_text(sample_detections)
    prompt = build_inspection_prompt(detections_text, extra_context="Pipeline X, segment 4")
    assert "Pipeline X, segment 4" in prompt


def test_clean_llm_output_strips_whitespace():
    assert clean_llm_output("  hello world  \n") == "hello world"


def test_clean_llm_output_strips_code_fences():
    assert clean_llm_output("```\nhello\n```") == "hello"


def test_severity_to_risk_level_empty():
    assert severity_to_risk_level([]) == "Low"


def test_severity_to_risk_level_levels():
    assert severity_to_risk_level(["mild_corrosion"]) == "Medium"
    assert severity_to_risk_level(["moderate_corrosion"]) == "High"
    assert severity_to_risk_level(["severe_corrosion"]) == "Critical"
    assert severity_to_risk_level(["no_corrosion", "severe_corrosion"]) == "Critical"
    assert severity_to_risk_level(["no_corrosion"]) == "Low"
