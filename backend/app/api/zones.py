from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from backend.app.database.database import get_db
from backend.app.schemas.zone_schemas import ZoneCreate, ZoneUpdate, ZoneOut
from backend.app.services.zone_service import ZoneService
from backend.app.api.auth import get_current_user, check_role
from backend.app.schemas.auth_schemas import UserOut
from backend.app.core.exceptions import PPEException

router = APIRouter()

@router.get("", response_model=List[ZoneOut])
def get_zones(
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(get_current_user)
):
    """
    Returns registered safety zones.
    """
    zone_service = ZoneService(db)
    return zone_service.list_zones()

@router.post("", response_model=ZoneOut, status_code=status.HTTP_201_CREATED)
def add_zone(
    zone_in: ZoneCreate,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(check_role(["Admin", "Safety_Manager"]))
):
    """
    Creates a new safety zone configuration. (Admin/Safety Manager only).
    """
    zone_service = ZoneService(db)
    try:
        return zone_service.create_zone(zone_in.dict())
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

@router.get("/{zone_id}", response_model=ZoneOut)
def get_zone(
    zone_id: str,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(get_current_user)
):
    """
    Retrieves configuration details for a specific safety zone ID.
    """
    zone_service = ZoneService(db)
    try:
        return zone_service.get_zone_by_id(zone_id)
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

@router.put("/{zone_id}", response_model=ZoneOut)
def modify_zone(
    zone_id: str,
    zone_update: ZoneUpdate,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(check_role(["Admin", "Safety_Manager"]))
):
    """
    Updates properties of a safety zone rule set. (Admin/Safety Manager only).
    """
    zone_service = ZoneService(db)
    try:
        return zone_service.update_zone(zone_id, zone_update.dict(exclude_unset=True))
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

@router.delete("/{zone_id}", response_model=ZoneOut)
def remove_zone(
    zone_id: str,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(check_role(["Admin"]))
):
    """
    Deletes a safety zone. Restricted to Administrators.
    """
    zone_service = ZoneService(db)
    try:
        return zone_service.delete_zone(zone_id)
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
