"""
Unit tests for models/llm_module/llm_reasoning.py

These tests use the offline fallback path (no API key configured) so they
run without network access or API credentials.
"""

import pytest

from models.llm_module.llm_reasoning import CorrosionLLMReasoner


@pytest.fixture
def reasoner_no_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    return CorrosionLLMReasoner(provider="anthropic", model_name="claude-sonnet-4-6")


def test_offline_fallback_report_structure(reasoner_no_key, sample_detections):
    result = reasoner_no_key.generate_report(sample_detections)

    assert "report" in result
    assert "risk_level" in result
    assert "num_detections" in result

    assert result["num_detections"] == len(sample_detections)
    assert result["risk_level"] == "Critical"  # severe_corrosion present
    assert "Summary" in result["report"]
    assert "Recommended Actions" in result["report"]


def test_offline_fallback_no_detections(reasoner_no_key):
    result = reasoner_no_key.generate_report([])

    assert result["num_detections"] == 0
    assert result["risk_level"] == "Low"
    assert "No corrosion regions" in result["report"]


def test_reasoner_uses_config_values(config, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    llm_cfg = config["llm_module"]
    reasoner = CorrosionLLMReasoner(
        provider=llm_cfg["provider"],
        model_name=llm_cfg["model_name"],
        system_prompt=llm_cfg["system_prompt"],
        temperature=llm_cfg["temperature"],
        max_tokens=llm_cfg["max_tokens"],
    )

    assert reasoner.provider == llm_cfg["provider"]
    assert reasoner.model_name == llm_cfg["model_name"]
    assert reasoner.temperature == llm_cfg["temperature"]
    assert reasoner.max_tokens == llm_cfg["max_tokens"]


def test_unsupported_provider_raises_on_call(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "dummy")
    reasoner = CorrosionLLMReasoner(provider="unsupported_provider", api_key="dummy")

    with pytest.raises(ValueError):
        reasoner._get_client()


def test_chat_without_context_offline(reasoner_no_key):
    reply = reasoner_no_key.chat("What's the status?", context=None)
    assert "upload an inspection image" in reply.lower()


def test_chat_with_context_offline(reasoner_no_key, sample_detections):
    report = reasoner_no_key.generate_report(sample_detections)
    context = {
        "detections": sample_detections,
        "summary": {"num_detections": report["num_detections"], "risk_level": report["risk_level"]},
        "inspection_report": report["report"],
    }

    reply = reasoner_no_key.chat("What's the risk level?", context=context)
    assert "Critical" in reply
    assert "risk level" in reply.lower()


def test_chat_offline_fallback_without_context(reasoner_no_key):
    reply = reasoner_no_key.chat("What does this app do?")
    assert "Offline mode" in reply
    assert "What does this app do?" in reply


def test_chat_offline_fallback_with_context(reasoner_no_key, sample_detections):
    context = {
        "detections": sample_detections,
        "summary": {"num_detections": 2, "risk_level": "Critical"},
        "inspection_report": "Sample report",
    }
    reply = reasoner_no_key.chat("Is this urgent?", context=context)
    assert "Critical" in reply
    assert "2 region" in reply
