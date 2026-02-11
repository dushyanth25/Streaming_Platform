"""REST endpoints for governance and audit logs."""
from fastapi import APIRouter, HTTPException

from app.services.audit_service import list_logs, get_log

router = APIRouter()


@router.get("/logs", response_model=list)
def audit_list(limit: int = 100):
    return list_logs(limit=limit)


@router.get("/logs/{log_id}", response_model=dict)
def audit_get(log_id: str):
    entry = get_log(log_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Audit log entry not found")
    return entry
