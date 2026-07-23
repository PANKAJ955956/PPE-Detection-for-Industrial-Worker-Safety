from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from backend.app.database.database import get_db
from backend.app.schemas.system_settings_schemas import SystemSettingsOut, SystemSettingsUpdate, SystemSettingsBatch
from backend.app.services.system_settings_service import SystemSettingsService
from backend.app.api.auth import get_current_user, check_role
from backend.app.schemas.auth_schemas import UserOut

router = APIRouter()

@router.get("", response_model=List[SystemSettingsOut])
def get_all_settings(
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(check_role(["Admin"]))
):
    """
    Retrieves all global system settings. (Admin only).
    """
    settings_service = SystemSettingsService(db)
    return settings_service.get_all_settings()

@router.put("/{key}", response_model=SystemSettingsOut)
def update_setting(
    key: str,
    setting_in: SystemSettingsUpdate,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(check_role(["Admin"]))
):
    """
    Modifies a specific system setting parameter. (Admin only).
    """
    settings_service = SystemSettingsService(db)
    return settings_service.update_setting(key, setting_in.value, setting_in.description)

@router.post("/batch", status_code=status.HTTP_200_OK)
def update_settings_batch(
    batch_in: SystemSettingsBatch,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(check_role(["Admin"]))
):
    """
    Modifies multiple settings at once. (Admin only).
    """
    settings_service = SystemSettingsService(db)
    for key, val in batch_in.settings.items():
        settings_service.update_setting(key, str(val), batch_in.description)
    return {"status": "success", "message": "Batch configurations updated successfully."}
