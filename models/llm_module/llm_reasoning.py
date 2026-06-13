"""
GenAI / LLM reasoning module.

Takes structured corrosion-detection output from the vision model and
generates a natural-language inspection report using either the Anthropic
or OpenAI API. Also powers the conversational "Assistant" chat panel.
"""

import os
from typing import List, Dict, Optional

from utils.text_utils import (
    detections_to_text,
    build_inspection_prompt,
    clean_llm_output,
    severity_to_risk_level,
)


class CorrosionLLMReasoner:
    """
    Wrapper around an LLM provider that turns vision-model detections into
    a human-readable inspection report, and answers follow-up chat
    questions grounded in that context.

    Parameters
    ----------
    provider : str
        "anthropic" or "openai".
    model_name : str
        The model identifier to use (e.g., "claude-sonnet-4-6").
    system_prompt : str
        System prompt describing the assistant's role.
    temperature : float
        Sampling temperature.
    max_tokens : int
        Maximum tokens to generate.
    api_key : Optional[str]
        API key. If not provided, read from the environment
        (ANTHROPIC_API_KEY or OPENAI_API_KEY).
    """

    def __init__(
        self,
        provider: str = "anthropic",
        model_name: str = "claude-sonnet-4-6",
        system_prompt: str = "",
        temperature: float = 0.3,
        max_tokens: int = 1024,
        api_key: Optional[str] = None,
    ):
        self.provider = provider.lower()
        self.model_name = model_name
        self.system_prompt = system_prompt or (
            "You are an expert structural inspection assistant. Given "
            "detected corrosion regions, severity levels, and confidence "
            "scores from a computer-vision model, write a clear, concise "
            "inspection summary, risk assessment, and recommended "
            "maintenance actions."
        )
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.api_key = api_key or self._default_api_key()

        self._client = None

    def _default_api_key(self) -> Optional[str]:
        if self.provider == "anthropic":
            return os.environ.get("ANTHROPIC_API_KEY")
        if self.provider == "openai":
            return os.environ.get("OPENAI_API_KEY")
        return None

    def _get_client(self):
        if self._client is not None:
            return self._client

        if self.provider == "anthropic":
            import anthropic

            self._client = anthropic.Anthropic(api_key=self.api_key)
        elif self.provider == "openai":
            import openai

            self._client = openai.OpenAI(api_key=self.api_key)
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

        return self._client

    def generate_report(
        self, detections: List[Dict], extra_context: str = ""
    ) -> Dict:
        """
        Generate an inspection report from a list of detections.

        Returns
        -------
        Dict
            {
                "report": "<LLM-generated text>",
                "risk_level": "High",
                "num_detections": 3
            }
        """
        detections_text = detections_to_text(detections)
        prompt = build_inspection_prompt(detections_text, extra_context)

        if not self.api_key:
            # Graceful offline fallback - useful for local dev/testing
            report_text = self._offline_fallback_report(detections_text)
        else:
            report_text = self._call_llm(prompt)

        labels = [d.get("label", "") for d in detections]

        return {
            "report": clean_llm_output(report_text),
            "risk_level": severity_to_risk_level(labels),
            "num_detections": len(detections),
        }

    def chat(
        self,
        message: str,
        history: Optional[List[Dict[str, str]]] = None,
        context: Optional[Dict] = None,
    ) -> str:
        """
        Conversational assistant endpoint used by the frontend "Assistant"
        panel. The optional `context` dict (typically the most recent
        `/predict` result) is injected into the system prompt so the
        assistant can answer questions about the latest inspection.

        Parameters
        ----------
        message : str
            The user's chat message.
        history : Optional[List[Dict[str, str]]]
            Prior turns as [{"role": "user"|"assistant", "content": "..."}].
        context : Optional[Dict]
            Latest inference result (detections, summary, report) for
            grounding the assistant's answers.

        Returns
        -------
        str
            The assistant's reply text.
        """
        history = history or []

        system_prompt = self.system_prompt
        if context and context.get("detections") is not None:
            detections_text = detections_to_text(context.get("detections", []))
            risk_level = context.get("summary", {}).get("risk_level", "Unknown")
            system_prompt = (
                f"{self.system_prompt}\n\n"
                "The user is discussing the following inspection result:\n"
                f"{detections_text}\n"
                f"Overall risk level: {risk_level}\n"
                f"Inspection report:\n{context.get('inspection_report', '')}\n\n"
                "Answer the user's questions about this inspection clearly "
                "and concisely. If asked something unrelated, answer "
                "helpfully as a structural-inspection assistant."
            )

        if not self.api_key:
            return self._offline_fallback_chat(message, context)

        messages = history + [{"role": "user", "content": message}]
        return clean_llm_output(self._call_chat(messages, system_prompt))

    def _call_llm(self, prompt: str) -> str:
        client = self._get_client()

        if self.provider == "anthropic":
            response = client.messages.create(
                model=self.model_name,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                system=self.system_prompt,
                messages=[{"role": "user", "content": prompt}],
            )
            return "".join(
                block.text for block in response.content if hasattr(block, "text")
            )

        if self.provider == "openai":
            response = client.chat.completions.create(
                model=self.model_name,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt},
                ],
            )
            return response.choices[0].message.content

        raise ValueError(f"Unsupported provider: {self.provider}")

    def _call_chat(self, messages: List[Dict[str, str]], system_prompt: str) -> str:
        client = self._get_client()

        if self.provider == "anthropic":
            response = client.messages.create(
                model=self.model_name,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                system=system_prompt,
                messages=messages,
            )
            return "".join(
                block.text for block in response.content if hasattr(block, "text")
            )

        if self.provider == "openai":
            response = client.chat.completions.create(
                model=self.model_name,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                messages=[{"role": "system", "content": system_prompt}] + messages,
            )
            return response.choices[0].message.content

        raise ValueError(f"Unsupported provider: {self.provider}")

    @staticmethod
    def _offline_fallback_chat(message: str, context: Optional[Dict]) -> str:
        """Deterministic reply used when no LLM API key is configured."""
        if context and context.get("detections") is not None:
            risk_level = context.get("summary", {}).get("risk_level", "Unknown")
            num_detections = context.get("summary", {}).get("num_detections", 0)
            return (
                f"(Offline mode) I received your message: \"{message}\".\n"
                f"The most recent inspection found {num_detections} region(s) "
                f"of interest with an overall risk level of '{risk_level}'. "
                "Configure an LLM API key to enable full conversational "
                "answers about this inspection."
            )
        return (
            f"(Offline mode) I received your message: \"{message}\".\n"
            "Please upload an inspection image first, then ask me about "
            "the results. Configure an LLM API key to enable full "
            "conversational responses."
        )

    @staticmethod
    def _offline_fallback_report(detections_text: str) -> str:
        """A deterministic, template-based report used when no API key is
        configured (e.g., during local development or CI)."""
        return (
            "1. Summary\n"
            f"{detections_text}\n\n"
            "2. Severity Assessment\n"
            "Severity levels are based on the labels and confidence scores "
            "produced by the vision model above.\n\n"
            "3. Risk Level\n"
            "See 'risk_level' field for an automatically derived estimate.\n\n"
            "4. Recommended Actions\n"
            "- Schedule a follow-up visual inspection for flagged regions.\n"
            "- Prioritize areas labeled 'severe_corrosion' for immediate "
            "maintenance.\n"
            "- Re-inspect 'moderate_corrosion' areas within the next "
            "maintenance cycle.\n"
            "(Note: this is an offline fallback report. Configure an LLM "
            "API key for AI-generated narrative reports.)"
        )
