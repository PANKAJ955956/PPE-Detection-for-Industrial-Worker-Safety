from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import Any

from backend.app.database.database import get_db
from backend.app.schemas.auth_schemas import UserRegister, UserLogin, Token, TokenRefresh, UserOut
from backend.app.services.auth_service import AuthService
from backend.app.repositories.user_repository import UserRepository
from backend.app.core import security
from backend.app.core.exceptions import PPEException

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> UserOut:
    """
    Dependency that decodes the JWT token and verifies the user profile.
    """
    payload = security.decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    username: str = payload.get("sub")
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing subject identity claims",
        )
    
    user_repo = UserRepository(db)
    user = user_repo.get_by_username(username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User associated with token not found",
        )
    return UserOut.from_orm(user)

def check_role(required_roles: list):
    """
    Checks if the active user matches one of the authorized roles.
    """
    def dependency(current_user: UserOut = Depends(get_current_user)):
        if current_user.role not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this operation."
            )
        return current_user
    return dependency

@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(user_in: UserRegister, db: Session = Depends(get_db)):
    """
    Registers a new system user profile. (Admin only or public initial signup)
    """
    auth_service = AuthService(db)
    try:
        user = auth_service.register_user(user_in.dict())
        return UserOut.from_orm(user)
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Authenticates username/email credentials and issues bearer tokens.
    """
    auth_service = AuthService(db)
    try:
        token_payload = auth_service.authenticate_user(form_data.username, form_data.password)
        return Token(**token_payload)
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

@router.post("/refresh", response_model=Any)
def refresh_token(token_in: TokenRefresh, db: Session = Depends(get_db)):
    """
    Refreshes expired short-lived access sessions using an active refresh token.
    """
    auth_service = AuthService(db)
    try:
        new_tokens = auth_service.refresh_session_token(token_in.refresh_token)
        return new_tokens
    except PPEException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
