from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from backend.app.database.database import get_db
from backend.app.schemas.camera_schemas import CameraCreate, CameraUpdate, CameraOut
from backend.app.services.camera_service import CameraService
from backend.app.api.auth import get_current_user, check_role
from backend.app.schemas.auth_schemas import UserOut
from backend.app.core.exceptions import PPEException

router = APIRouter()

@router.get("", response_model=List[CameraOut])
def get_cameras(
    active_only: bool = False,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(get_current_user)
):
    """
    Returns registered CCTV camera feeds.
    """
    camera_service = CameraService(db)
    return camera_service.list_cameras(active_only=active_only)

@router.post("", response_model=CameraOut, status_code=status.HTTP_201_CREATED)
def add_camera(
    cam_in: CameraCreate,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(check_role(["Admin", "Safety_Manager"]))
):
    """
    Registers a new camera. Restricted to Admins and Safety Managers.
    """
    camera_service = CameraService(db)
    try:
        return camera_service.register_camera(cam_in.dict())
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

@router.get("/{camera_id}", response_model=CameraOut)
def get_camera(
    camera_id: str,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(get_current_user)
):
    """
    Retrieves configuration details for a specific camera ID.
    """
    camera_service = CameraService(db)
    try:
        return camera_service.get_camera_by_id(camera_id)
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

@router.put("/{camera_id}", response_model=CameraOut)
def modify_camera(
    camera_id: str,
    cam_update: CameraUpdate,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(check_role(["Admin", "Safety_Manager"]))
):
    """
    Updates properties of an existing camera. (Admin/Safety Manager only).
    """
    camera_service = CameraService(db)
    try:
        return camera_service.update_camera(camera_id, cam_update.dict(exclude_unset=True))
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

@router.delete("/{camera_id}", response_model=CameraOut)
def remove_camera(
    camera_id: str,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(check_role(["Admin"]))
):
    """
    Deletes a camera registry. Restricted to Administrators.
    """
    camera_service = CameraService(db)
    try:
        return camera_service.delete_camera(camera_id)
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
