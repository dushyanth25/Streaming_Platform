"""Full analysis pipeline: Game Theory + MCDM + Optimization → structured result."""
from datetime import datetime
from typing import Optional

from app.models.schemas import (
    FullAnalysisRequest,
    FullAnalysisResult,
    GameTheoryRequest,
    MCDMRequest,
    OptimizationRequest,
    CriteriaWeights,
)
from app.services.game_theory import GameTheoryEngine
from app.services.mcdm import MCDMEngine
from app.services.optimization import OptimizationEngine
from app.db import ScenarioStore, StrategyStore


def run_full_analysis(request: FullAnalysisRequest) -> FullAnalysisResult:
    """
    Run Game Theory, MCDM, and Optimization; pick recommended strategy/weights.
    Decision is deterministic; Groq is used only later for explanation.
    """
    scenario = ScenarioStore.get(request.scenario_id)
    if not scenario:
        raise ValueError(f"Scenario not found: {request.scenario_id}")
    strategies = [StrategyStore.get(sid) for sid in request.strategy_ids]
    strategies = [s for s in strategies if s]
    if not strategies:
        raise ValueError("No valid strategies found")

    weights_obj = scenario.get("criteria_weights") or {}
    if isinstance(weights_obj, dict):
        w = weights_obj
    else:
        w = weights_obj.model_dump() if hasattr(weights_obj, "model_dump") else {}
    revenue = w.get("revenue", 0.25)
    user_sat = w.get("user_satisfaction", 0.25)
    legal = w.get("legal_risk", 0.25)
    brand = w.get("brand_reputation", 0.25)
    weight_list = [revenue, user_sat, legal, brand]
    s = sum(weight_list)
    if s <= 0:
        weight_list = [0.25] * 4
    else:
        weight_list = [x / s for x in weight_list]

    strategy_ids = [s["id"] for s in strategies]
    strategy_names = [s["name"] for s in strategies]

    # Game Theory (if payoff matrix provided)
    game_result = None
    if request.payoff_matrix and len(request.payoff_matrix) > 0:
        gt_req = GameTheoryRequest(
            payoff_matrix=request.payoff_matrix,
            maximize=True,
        )
        game_result = GameTheoryEngine.compute(gt_req)

    # MCDM (criteria matrix: one row per strategy, 4 cols)
    criteria_matrix = request.criteria_matrix
    if not criteria_matrix or len(criteria_matrix) != len(strategies):
        # Default: synthetic scores by censorship level
        criteria_matrix = []
        for st in strategies:
            level = (st.get("censorship_level") or "balanced").lower()
            if level == "open":
                criteria_matrix.append([0.8, 0.9, 0.4, 0.5])
            elif level == "strict":
                criteria_matrix.append([0.5, 0.5, 0.9, 0.9])
            else:
                criteria_matrix.append([0.7, 0.7, 0.7, 0.7])
    mcdm_req = MCDMRequest(
        alternatives=strategy_ids,
        criteria_matrix=criteria_matrix,
        weights=weight_list,
        method="wsm",
    )
    mcdm_result = MCDMEngine.compute(mcdm_req)
    scores_by_id = {r["alternative"]: r["score"] for r in mcdm_result.rankings}

    # Optimization: objective = MCDM scores
    obj_coeffs = [scores_by_id.get(sid, 0.5) for sid in strategy_ids]
    opt_req = OptimizationRequest(
        strategy_ids=strategy_ids,
        objective_coefficients=obj_coeffs,
    )
    opt_result = OptimizationEngine.compute(opt_req)

    # Recommendation: highest-weight strategy from optimization
    best_idx = max(range(len(opt_result.optimal_weights)), key=lambda i: opt_result.optimal_weights[i])
    recommended_id = strategy_ids[best_idx]

    return FullAnalysisResult(
        scenario_id=request.scenario_id,
        strategy_ids=strategy_ids,
        game_theory=game_result,
        mcdm=mcdm_result,
        optimization=opt_result,
        recommended_strategy_id=recommended_id,
        recommended_weights=opt_result.optimal_weights,
        timestamp=datetime.utcnow(),
    )
