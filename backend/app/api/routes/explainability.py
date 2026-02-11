"""REST endpoint for Groq-based explainability (reasoning only)."""
from fastapi import APIRouter
from app.models.schemas import ExplainabilityRequest, ExplainabilityResponse
from app.services.groq_explainability import GroqExplainabilityService

router = APIRouter()
groq_service = GroqExplainabilityService()


@router.post("/groq", response_model=ExplainabilityResponse)
def explainability_groq(request: ExplainabilityRequest):
    return groq_service.explain(request)
