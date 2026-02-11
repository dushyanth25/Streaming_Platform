"""Seed example strategies and scenarios for AICoGOV (run from backend dir)."""
import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db import init_db, StrategyStore, ScenarioStore
from app.models.schemas import StrategyCreate, ScenarioCreate, RegulatoryPressure, SentimentShift, CriteriaWeights


def seed():
    init_db()

    strategies = [
        StrategyCreate(
            name="Open / Minimal Censorship",
            description="Maximize user freedom; minimal content restrictions. Higher user satisfaction, higher legal/brand risk.",
            censorship_level="open",
        ),
        StrategyCreate(
            name="Balanced / Adaptive Censorship",
            description="Moderate restrictions that adapt to region and context. Balance revenue, satisfaction, and risk.",
            censorship_level="balanced",
        ),
        StrategyCreate(
            name="Strict / Risk-Averse Censorship",
            description="Conservative content policy; prioritize legal compliance and brand safety over engagement.",
            censorship_level="strict",
        ),
        StrategyCreate(
            name="EU-Compliant Strict",
            description="Content policy aligned with EU DSA and local laws; high compliance, lower engagement.",
            censorship_level="strict",
        ),
    ]
    for s in strategies:
        existing = [x for x in StrategyStore.list_all() if x["name"] == s.name]
        if not existing:
            StrategyStore.create(s)
            print(f"Created strategy: {s.name}")

    scenarios = [
        ScenarioCreate(
            name="EU Strict Regulation",
            description="High regulatory pressure in EU; strict compliance required.",
            regulatory_pressure=RegulatoryPressure.STRICT,
            public_sentiment=SentimentShift.NEUTRAL,
            regional_context="EU",
            criteria_weights=CriteriaWeights(revenue=0.2, user_satisfaction=0.2, legal_risk=0.35, brand_reputation=0.25),
        ),
        ScenarioCreate(
            name="APAC Balanced",
            description="Mixed regulatory environments; balanced weights.",
            regulatory_pressure=RegulatoryPressure.NEUTRAL,
            public_sentiment=SentimentShift.POSITIVE,
            regional_context="APAC",
            criteria_weights=CriteriaWeights(revenue=0.3, user_satisfaction=0.3, legal_risk=0.2, brand_reputation=0.2),
        ),
        ScenarioCreate(
            name="Lenient Market",
            description="Low regulatory pressure; growth-focused.",
            regulatory_pressure=RegulatoryPressure.LENIENT,
            public_sentiment=SentimentShift.POSITIVE,
            regional_context="US",
            criteria_weights=CriteriaWeights(revenue=0.35, user_satisfaction=0.35, legal_risk=0.15, brand_reputation=0.15),
        ),
        ScenarioCreate(
            name="Crisis – Negative Sentiment",
            description="Public backlash; need to protect brand and reduce legal risk.",
            regulatory_pressure=RegulatoryPressure.STRICT,
            public_sentiment=SentimentShift.NEGATIVE,
            regional_context="Global",
            criteria_weights=CriteriaWeights(revenue=0.15, user_satisfaction=0.2, legal_risk=0.35, brand_reputation=0.3),
        ),
    ]
    for sc in scenarios:
        existing = [x for x in ScenarioStore.list_all() if x["name"] == sc.name]
        if not existing:
            ScenarioStore.create(sc)
            print(f"Created scenario: {sc.name}")

    print("Seed complete.")


if __name__ == "__main__":
    seed()
