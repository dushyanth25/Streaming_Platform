"""REST endpoints for scenario CRUD."""
from fastapi import APIRouter, HTTPException

from app.models.schemas import ScenarioCreate, ScenarioUpdate
from app.services.scenario_service import scenario_service

router = APIRouter()


@router.get("", response_model=list)
def list_scenarios():
    return scenario_service.list_all()


@router.get("/{scenario_id}", response_model=dict)
def get_scenario(scenario_id: str):
    s = scenario_service.get(scenario_id)
    if not s:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return s


@router.post("", response_model=dict, status_code=201)
def create_scenario(data: ScenarioCreate):
    return scenario_service.create(data)


@router.patch("/{scenario_id}", response_model=dict)
def update_scenario(scenario_id: str, data: ScenarioUpdate):
    s = scenario_service.update(scenario_id, data)
    if not s:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return s


@router.delete("/{scenario_id}", status_code=204)
def delete_scenario(scenario_id: str):
    ok = scenario_service.delete(scenario_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return None
