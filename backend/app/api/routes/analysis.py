"""REST endpoints for Game Theory, MCDM, Optimization, and full analysis."""
from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    GameTheoryRequest,
    GameTheoryResult,
    MCDMRequest,
    MCDMResult,
    OptimizationRequest,
    OptimizationResult,
    FullAnalysisRequest,
    FullAnalysisResult,
    SensitivityRequest,
)
from app.services.game_theory import GameTheoryEngine
from app.services.mcdm import MCDMEngine
from app.services.optimization import OptimizationEngine
from app.services.full_analysis import run_full_analysis
from app.services.sensitivity import run_sensitivity
from app.services.audit_service import log_decision

router = APIRouter()


@router.post("/game-theory", response_model=GameTheoryResult)
def analysis_game_theory(request: GameTheoryRequest):
    return GameTheoryEngine.compute(request)


@router.post("/mcdm", response_model=MCDMResult)
def analysis_mcdm(request: MCDMRequest):
    return MCDMEngine.compute(request)


@router.post("/optimization", response_model=OptimizationResult)
def analysis_optimization(request: OptimizationRequest):
    return OptimizationEngine.compute(request)


@router.post("/full", response_model=FullAnalysisResult)
def analysis_full(request: FullAnalysisRequest):
    try:
        result = run_full_analysis(request)
        log_decision(
            action="full_analysis",
            scenario_id=request.scenario_id,
            strategy_ids=request.strategy_ids,
            results_summary={
                "recommended_strategy_id": result.recommended_strategy_id,
                "recommended_weights": result.recommended_weights,
                "mcdm_rankings": list(result.mcdm.rankings) if result.mcdm else None,
            },
            recommendation=result.recommended_strategy_id,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/sensitivity")
def analysis_sensitivity(body: SensitivityRequest):
    return run_sensitivity(
        alternatives=body.alternatives,
        criteria_matrix=body.criteria_matrix,
        base_weights=body.base_weights,
        variations=body.variations,
    )
