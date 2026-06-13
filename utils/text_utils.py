"""
Text utility functions used to format vision-model outputs into prompts
for the LLM reasoning module, and to clean/post-process LLM responses.
"""

from typing import List, Dict


def detections_to_text(detections: List[Dict]) -> str:
    """
    Convert a list of detection dicts into a structured, human-readable
    text block that can be embedded into an LLM prompt.

    Example detection dict:
        {
            "bbox": [34, 56, 210, 340],
            "label": "moderate_corrosion",
            "confidence": 0.87
        }
    """
    if not detections:
        return "No corrosion regions were detected in the image."

    lines = [f"Detected {len(detections)} region(s) of interest:"]
    for i, det in enumerate(detections, start=1):
        label = det.get("label", "unknown")
        conf = det.get("confidence", 0.0)
        bbox = det.get("bbox", [])
        lines.append(
            f"  {i}. Severity: {label.replace('_', ' ')}, "
            f"Confidence: {conf:.2%}, "
            f"Bounding box: {bbox}"
        )
    return "\n".join(lines)


def build_inspection_prompt(detections_text: str, extra_context: str = "") -> str:
    """
    Build the full user prompt sent to the LLM for generating an
    inspection report.
    """
    prompt = (
        "Analyze the following corrosion detection results from a "
        "computer-vision model and produce a concise inspection report.\n\n"
        f"{detections_text}\n"
    )

    if extra_context:
        prompt += f"\nAdditional context:\n{extra_context}\n"

    prompt += (
        "\nPlease structure your response with the following sections:\n"
        "1. Summary\n"
        "2. Severity Assessment\n"
        "3. Risk Level (Low / Medium / High / Critical)\n"
        "4. Recommended Actions\n"
    )
    return prompt


def clean_llm_output(text: str) -> str:
    """Basic cleanup of LLM-generated text (strip whitespace, remove
    leading/trailing code fences if present)."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").strip()
    return cleaned


def severity_to_risk_level(labels: List[str]) -> str:
    """
    Derive an overall risk level from a list of detected severity labels.
    """
    if not labels:
        return "Low"

    if "severe_corrosion" in labels:
        return "Critical"
    if "moderate_corrosion" in labels:
        return "High"
    if "mild_corrosion" in labels:
        return "Medium"
    return "Low"
