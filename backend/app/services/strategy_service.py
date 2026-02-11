"""Strategy CRUD and lookup."""
from app.db import StrategyStore
from app.models.schemas import StrategyCreate, StrategyUpdate


class StrategyService:
    def create(self, data: StrategyCreate):
        return StrategyStore.create(data)

    def get(self, id: str):
        return StrategyStore.get(id)

    def list_all(self):
        return StrategyStore.list_all()

    def update(self, id: str, data: StrategyUpdate):
        return StrategyStore.update(id, data)

    def delete(self, id: str):
        return StrategyStore.delete(id)


strategy_service = StrategyService()
