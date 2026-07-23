from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from backend.app.database.database import get_db
from backend.app.schemas.alert_schemas import AlertOut
from backend.app.schemas.violation_schemas import ViolationOut, ViolationResolve
from backend.app.repositories.alert_repository import AlertRepository
from backend.app.repositories.violation_repository import ViolationRepository
from backend.app.api.auth import get_current_user, check_role
from backend.app.schemas.auth_schemas import UserOut

router = APIRouter()

@router.get("", response_model=List[AlertOut])
def list_system_alerts(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(get_current_user)
):
    """
    Retrieves list of recent alert dispatches (SMS, Email, Slack, Telegram).
    """
    alert_repo = AlertRepository(db)
    return alert_repo.get_recent_alerts(limit=limit)

@router.get("/violations", response_model=List[ViolationOut])
def list_safety_violations(
    severity: Optional[str] = None,
    unresolved_only: bool = False,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(get_current_user)
):
    """
    Lists historical safety violations. Supports filtering by severity level and status.
    """
    violation_repo = ViolationRepository(db)
    if unresolved_only:
        return violation_repo.get_unresolved()
    if severity:
        return violation_repo.get_by_severity(severity=severity)
    return violation_repo.get_all()

@router.put("/violations/{violation_id}/resolve", response_model=ViolationOut)
def resolve_violation(
    violation_id: int,
    resolve_data: ViolationResolve,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(check_role(["Admin", "Safety_Manager"]))
):
    """
    Resolves an active safety violation, logging resolution notes and supervisor name.
    """
    violation_repo = ViolationRepository(db)
    violation = violation_repo.get(violation_id)
    if not violation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Safety violation record '{violation_id}' not found."
        )
        
    update_fields = {
        "is_resolved": True,
        "resolved_by": resolve_data.resolved_by,
        "resolution_notes": resolve_data.resolution_notes,
        "timestamp": violation.timestamp  # Retain original occurrence timestamp
    }
    
    return violation_repo.update(violation, update_fields)
