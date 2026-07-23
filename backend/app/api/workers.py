from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from backend.app.database.database import get_db
from backend.app.schemas.worker_schemas import WorkerCreate, WorkerUpdate, WorkerOut
from backend.app.services.worker_service import WorkerService
from backend.app.api.auth import get_current_user, check_role
from backend.app.schemas.auth_schemas import UserOut
from backend.app.core.exceptions import PPEException

router = APIRouter()

@router.get("", response_model=List[WorkerOut])
def get_workers(
    active_only: bool = False,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(get_current_user)
):
    """
    Returns registered worker profiles.
    """
    worker_service = WorkerService(db)
    return worker_service.list_workers(active_only=active_only)

@router.post("", response_model=WorkerOut, status_code=status.HTTP_201_CREATED)
def add_worker(
    worker_in: WorkerCreate,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(check_role(["Admin", "Safety_Manager"]))
):
    """
    Registers a new worker profile. (Admin/Safety Manager only).
    """
    worker_service = WorkerService(db)
    try:
        return worker_service.register_worker(worker_in.dict())
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

@router.get("/{worker_id}", response_model=WorkerOut)
def get_worker(
    worker_id: str,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(get_current_user)
):
    """
    Retrieves details for a specific worker by ID.
    """
    worker_service = WorkerService(db)
    try:
        return worker_service.get_worker_by_id(worker_id)
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

@router.put("/{worker_id}", response_model=WorkerOut)
def modify_worker(
    worker_id: str,
    worker_update: WorkerUpdate,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(check_role(["Admin", "Safety_Manager"]))
):
    """
    Modifies properties of a worker profile. (Admin/Safety Manager only).
    """
    worker_service = WorkerService(db)
    try:
        return worker_service.update_worker_status(worker_id, worker_update.dict(exclude_unset=True))
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

@router.delete("/{worker_id}", response_model=WorkerOut)
def remove_worker(
    worker_id: str,
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(check_role(["Admin"]))
):
    """
    Deletes a worker profile. Restricted to Administrators.
    """
    worker_service = WorkerService(db)
    try:
        return worker_service.delete_worker(worker_id)
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
