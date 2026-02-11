from fastapi import APIRouter
from .strategies import router as strategies_router
from .scenarios import router as scenarios_router
from .analysis import router as analysis_router
from .explainability import router as explainability_router
from .audit import router as audit_router

api_router = APIRouter()
api_router.include_router(strategies_router, prefix="/strategies", tags=["strategies"])
api_router.include_router(scenarios_router, prefix="/scenarios", tags=["scenarios"])
api_router.include_router(analysis_router, prefix="/analysis", tags=["analysis"])
api_router.include_router(explainability_router, prefix="/explainability", tags=["explainability"])
api_router.include_router(audit_router, prefix="/audit", tags=["audit"])

__all__ = ["api_router"]
