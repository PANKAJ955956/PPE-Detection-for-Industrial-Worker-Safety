from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from backend.app.database.database import get_db
from backend.app.schemas.auth_schemas import UserOut
from backend.app.repositories.user_repository import UserRepository
from backend.app.api.auth import get_current_user, check_role

router = APIRouter()

@router.get("/me", response_model=UserOut)
def read_current_user_profile(current_user: UserOut = Depends(get_current_user)):
    """
    Returns profile information for the authenticated active user.
    """
    return current_user

@router.get("", response_model=List[UserOut])
def list_system_users(
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(check_role(["Admin", "Safety_Manager"]))
):
    """
    Retrieves a list of all registered accounts. (Admin or Safety Manager restricted).
    """
    user_repo = UserRepository(db)
    return user_repo.get_all()
