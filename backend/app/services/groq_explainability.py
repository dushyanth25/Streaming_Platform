"""Explainable AI: Groq LLM for human-readable explanations (reasoning only)."""
import os
from datetime import datetime
from typing import Optional

from app.config import get_settings
from app.models.schemas import ExplainabilityRequest, ExplainabilityResponse


# Example Groq prompt template (structured for transparency)
GROQ_PROMPT_TEMPLATE = """You are an expert in content governance and policy analysis for streaming platforms.
Your role is to EXPLAIN decisions made by a decision-support system. You do NOT make the decision yourself.

## Context
The following numerical analysis has been produced by deterministic models (Game Theory, MCDM, Optimization):
- The system recommends policies based on payoff matrices, criteria weights, and linear optimization.
- Your job is to translate these results into clear, auditable, human-readable explanations.

## Scenario Summary
{scenario_summary}

## Analysis Result (numerical)
{analysis_result_json}

## Instructions
Provide a structured explanation that includes:
1. **Why this strategy (or mix) was chosen**: Link the numbers to the recommendation.
2. **Trade-offs involved**: What was gained vs. given up (e.g. revenue vs. risk).
3. **Risks of alternative strategies**: Briefly note what could go wrong with other options.

Be concise, professional, and avoid making new policy recommendations—only explain the given result.
Use clear headings and bullet points where helpful.
"""


class GroqExplainabilityService:
    """Calls Groq LLM only for explanation; never for the actual decision."""

    def __init__(self):
        self._client = None
        self._model = get_settings().groq_model

    def _get_client(self):
        if self._client is not None:
            return self._client
        try:
            from groq import Groq
            api_key = get_settings().groq_api_key or os.environ.get("GROQ_API_KEY")
            if not api_key:
                return None
            self._client = Groq(api_key=api_key)
            return self._client
        except Exception:
            return None

    def explain(self, request: ExplainabilityRequest) -> ExplainabilityResponse:
        """Generate explanation from structured analysis result."""
        import json
        scenario_summary = request.scenario_summary
        analysis_result_json = json.dumps(request.analysis_result, indent=2)
        prompt = GROQ_PROMPT_TEMPLATE.format(
            scenario_summary=scenario_summary,
            analysis_result_json=analysis_result_json,
        )
        if request.question:
            prompt += f"\n\n## Additional question\n{request.question}\n"

        client = self._get_client()
        if not client:
            return ExplainabilityResponse(
                explanation="Explanation unavailable: Groq API key not configured. Set GROQ_API_KEY or groq_api_key in config.",
                trade_offs="N/A",
                risks_alternatives="N/A",
                model_used="none",
                timestamp=datetime.utcnow(),
            )

        try:
            chat = client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": "You explain policy analysis results clearly and concisely. You do not make policy decisions."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=1024,
            )
            text = chat.choices[0].message.content if chat.choices else ""
            # Simple split for trade-offs and risks if LLM uses sections
            trade_offs = None
            risks = None
            if "Trade-offs" in text or "trade-off" in text.lower():
                for block in text.split("\n\n"):
                    if "trade-off" in block.lower() or "Trade-off" in block:
                        trade_offs = block.strip()
                        break
            if "Risks of alternative" in text or "risks" in text.lower():
                for block in text.split("\n\n"):
                    if "risk" in block.lower() and "alternative" in block.lower():
                        risks = block.strip()
                        break
            return ExplainabilityResponse(
                explanation=text,
                trade_offs=trade_offs,
                risks_alternatives=risks,
                model_used=self._model,
                timestamp=datetime.utcnow(),
            )
        except Exception as e:
            return ExplainabilityResponse(
                explanation=f"Explanation generation failed: {str(e)}. The decision was still made by the deterministic engines.",
                trade_offs=None,
                risks_alternatives=None,
                model_used=self._model,
                timestamp=datetime.utcnow(),
            )
