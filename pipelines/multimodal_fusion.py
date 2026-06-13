"""
Multimodal fusion: combine the structured output of the vision model
(bounding boxes, severity labels, confidence scores) with the
natural-language output of the LLM reasoning module into a single,
unified result object.
"""

from typing import Dict, List
from datetime import datetime, timezone


def fuse_results(
    image_path: str,
    detections: List[Dict],
    llm_report: Dict,
) -> Dict:
    """
    Combine vision-model detections and LLM-generated report into a single
    structured response suitable for an API response or UI display.

    Parameters
    ----------
    image_path : str
        Path to the original input image.
    detections : List[Dict]
        Detections from the vision model.
    llm_report : Dict
        Output of `CorrosionLLMReasoner.generate_report`, containing
        "report", "risk_level", and "num_detections".

    Returns
    -------
    Dict
        Unified result object.
    """
    return {
        "image_path": image_path,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "detections": detections,
        "summary": {
            "num_detections": llm_report.get("num_detections", len(detections)),
            "risk_level": llm_report.get("risk_level", "Unknown"),
        },
        "inspection_report": llm_report.get("report", ""),
    }
