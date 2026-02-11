"""REST endpoints for strategy CRUD."""
from fastapi import APIRouter, HTTPException

from app.models.schemas import StrategyCreate, StrategyUpdate, Strategy
from app.services.strategy_service import strategy_service

router = APIRouter()


@router.get("", response_model=list)
def list_strategies():
    return strategy_service.list_all()


@router.get("/{strategy_id}", response_model=dict)
def get_strategy(strategy_id: str):
    s = strategy_service.get(strategy_id)
    if not s:
        raise HTTPException(status_code=404, detail="Strategy not found")
    return s


@router.post("", response_model=dict, status_code=201)
def create_strategy(data: StrategyCreate):
    return strategy_service.create(data)


@router.patch("/{strategy_id}", response_model=dict)
def update_strategy(strategy_id: str, data: StrategyUpdate):
    s = strategy_service.update(strategy_id, data)
    if not s:
        raise HTTPException(status_code=404, detail="Strategy not found")
    return s


@router.delete("/{strategy_id}", status_code=204)
def delete_strategy(strategy_id: str):
    ok = strategy_service.delete(strategy_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Strategy not found")
    return None
