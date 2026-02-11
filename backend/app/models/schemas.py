"""Pydantic schemas for API and domain models."""
from datetime import datetime
from enum import Enum
from typing import Optional, Any
from pydantic import BaseModel, Field


# ----- Enums -----
class Role(str, Enum):
    POLICY_ANALYST = "policy_analyst"
    COMPLIANCE_OFFICER = "compliance_officer"
    DECISION_MAKER = "decision_maker"


class RegulatoryPressure(str, Enum):
    LENIENT = "lenient"
    NEUTRAL = "neutral"
    STRICT = "strict"


class SentimentShift(str, Enum):
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    POSITIVE = "positive"


# ----- Strategy -----
class StrategyBase(BaseModel):
    name: str
    description: str
    censorship_level: str  # open | balanced | strict
    metadata: Optional[dict[str, Any]] = None


class StrategyCreate(StrategyBase):
    pass


class StrategyUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    censorship_level: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None


class Strategy(StrategyBase):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ----- Scenario -----
class CriteriaWeights(BaseModel):
    revenue: float = Field(ge=0, le=1, default=0.25)
    user_satisfaction: float = Field(ge=0, le=1, default=0.25)
    legal_risk: float = Field(ge=0, le=1, default=0.25)
    brand_reputation: float = Field(ge=0, le=1, default=0.25)


class ScenarioBase(BaseModel):
    name: str
    description: Optional[str] = None
    regulatory_pressure: RegulatoryPressure = RegulatoryPressure.NEUTRAL
    public_sentiment: SentimentShift = SentimentShift.NEUTRAL
    regional_context: Optional[str] = None
    criteria_weights: CriteriaWeights = Field(default_factory=CriteriaWeights)


class ScenarioCreate(ScenarioBase):
    pass


class ScenarioUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    regulatory_pressure: Optional[RegulatoryPressure] = None
    public_sentiment: Optional[SentimentShift] = None
    regional_context: Optional[str] = None
    criteria_weights: Optional[CriteriaWeights] = None


class Scenario(ScenarioBase):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ----- Game Theory -----
class GameTheoryRequest(BaseModel):
    payoff_matrix: list[list[float]]  # rows = our strategies, cols = nature/opponent
    maximize: bool = True  # True = maximize our payoff


class GameTheoryResult(BaseModel):
    maximin_value: float
    maximin_strategy_index: int
    minimax_value: Optional[float] = None
    minimax_strategy_index: Optional[int] = None
    nash_equilibrium: Optional[list[tuple[int, int]]] = None
    saddle_point: Optional[tuple[int, int]] = None
    interpretation: str


# ----- MCDM -----
class MCDMRequest(BaseModel):
    alternatives: list[str]  # strategy ids or names
    criteria_matrix: list[list[float]]  # [alternative][criterion] = score 0-1
    weights: list[float]  # sum = 1, order: revenue, user_satisfaction, legal_risk, brand_reputation
    method: str = "wsm"  # wsm | wpm


class MCDMResult(BaseModel):
    rankings: list[dict[str, Any]]  # [{ "alternative": str, "score": float, "rank": int }]
    method: str
    weights_used: list[float]


class SensitivityRequest(BaseModel):
    alternatives: list[str]
    criteria_matrix: list[list[float]]
    base_weights: list[float]
    variations: Optional[list[dict[str, Any]]] = None  # [{"name": str, "weights": list[float]}]


# ----- Optimization -----
class OptimizationRequest(BaseModel):
    strategy_ids: list[str]
    objective_coefficients: list[float]  # per-strategy contribution to objective
    constraints: Optional[list[dict[str, Any]]] = None  # optional extra constraints


class OptimizationResult(BaseModel):
    optimal_weights: list[float]
    strategy_ids: list[str]
    objective_value: float
    status: str
    message: Optional[str] = None


# ----- Full Analysis -----
class FullAnalysisRequest(BaseModel):
    scenario_id: str
    strategy_ids: list[str]
    payoff_matrix: Optional[list[list[float]]] = None
    criteria_matrix: Optional[list[list[float]]] = None


class FullAnalysisResult(BaseModel):
    scenario_id: str
    strategy_ids: list[str]
    game_theory: Optional[GameTheoryResult] = None
    mcdm: Optional[MCDMResult] = None
    optimization: Optional[OptimizationResult] = None
    recommended_strategy_id: Optional[str] = None
    recommended_weights: Optional[list[float]] = None
    timestamp: datetime


# ----- Explainability (Groq) -----
class ExplainabilityRequest(BaseModel):
    analysis_result: dict[str, Any]
    scenario_summary: str
    question: Optional[str] = None  # e.g. "Why was this strategy chosen?"


class ExplainabilityResponse(BaseModel):
    explanation: str
    trade_offs: Optional[str] = None
    risks_alternatives: Optional[str] = None
    model_used: str
    timestamp: datetime


# ----- Audit -----
class AuditLogEntry(BaseModel):
    id: str
    timestamp: datetime
    user_role: Optional[str] = None
    action: str
    scenario_id: Optional[str] = None
    scenario_name: Optional[str] = None
    strategy_ids: list[str] = []
    results_summary: Optional[dict[str, Any]] = None
    explanation_snippet: Optional[str] = None
    recommendation: Optional[str] = None
