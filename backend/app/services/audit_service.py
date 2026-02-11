"""Governance & Audit: log decisions and retrieve history."""
from datetime import datetime
from app.db import AuditStore


def log_decision(
    action: str,
    scenario_id: str = None,
    scenario_name: str = None,
    strategy_ids: list = None,
    results_summary: dict = None,
    explanation_snippet: str = None,
    recommendation: str = None,
    user_role: str = None,
) -> dict:
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "user_role": user_role,
        "action": action,
        "scenario_id": scenario_id,
        "scenario_name": scenario_name,
        "strategy_ids": strategy_ids or [],
        "results_summary": results_summary or {},
        "explanation_snippet": (explanation_snippet or "")[:500],
        "recommendation": recommendation,
    }
    return AuditStore.append(entry)


def list_logs(limit: int = 100) -> list:
    return AuditStore.list_all(limit=limit)


def get_log(id: str):
    return AuditStore.get(id)


audit_service = type("AuditService", (), {
    "log_decision": staticmethod(log_decision),
    "list_logs": staticmethod(list_logs),
    "get_log": staticmethod(get_log),
})()
