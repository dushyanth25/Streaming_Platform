"""Scenario CRUD and lookup."""
from app.db import ScenarioStore
from app.models.schemas import ScenarioCreate, ScenarioUpdate


class ScenarioService:
    def create(self, data: ScenarioCreate):
        return ScenarioStore.create(data)

    def get(self, id: str):
        return ScenarioStore.get(id)

    def list_all(self):
        return ScenarioStore.list_all()

    def update(self, id: str, data: ScenarioUpdate):
        return ScenarioStore.update(id, data)

    def delete(self, id: str):
        return ScenarioStore.delete(id)


scenario_service = ScenarioService()
