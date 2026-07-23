from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from datetime import timedelta

from backend.app.models.user import User
from backend.app.repositories.user_repository import UserRepository
from backend.app.core import security
from backend.app.core.exceptions import UserAlreadyExistsError, InvalidCredentialsError, UserNotFoundError

class AuthService:
    """
    Manages accounts authentication, password verification, and JWT session token issuances.
    """
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)

    def register_user(self, user_data: Dict[str, Any]) -> User:
        """
        Creates a new user profile with a hashed password, enforcing uniqueness on email and username.
        """
        # Verify user does not already exist
        if self.user_repo.get_by_username(user_data["username"]):
            raise UserAlreadyExistsError("Username already registered.")
            
        if self.user_repo.get_by_email(user_data["email"]):
            raise UserAlreadyExistsError("Email already registered.")

        # Hash credentials password
        hashed_password = security.get_password_hash(user_data["password"])
        
        new_user = User(
            username=user_data["username"],
            email=user_data["email"],
            password_hash=hashed_password,
            role=user_data.get("role", "Supervisor")
        )
        
        return self.user_repo.create(new_user)

    def authenticate_user(self, username: str, password: str) -> Dict[str, Any]:
        """
        Validates login credentials. On success, issues Access and Refresh tokens.
        """
        user = self.user_repo.get_by_username(username)
        if not user:
            # Fallback check by email
            user = self.user_repo.get_by_email(username)
            
        if not user or not security.verify_password(password, user.password_hash):
            raise InvalidCredentialsError("Incorrect username or password.")
            
        if not user.is_active:
            raise InvalidCredentialsError("User account has been disabled.")

        # Create JWT payload tokens
        access_token = security.create_access_token(subject=user.username)
        refresh_token = security.create_refresh_token(subject=user.username)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role
            }
        }

    def refresh_session_token(self, refresh_token: str) -> Dict[str, str]:
        """
        Validates a refresh token and generates a new active short-lived access token.
        """
        payload = security.decode_token(refresh_token)
        if not payload:
            raise InvalidCredentialsError("Invalid or expired session refresh token.")
            
        username = payload.get("sub")
        if not username:
            raise InvalidCredentialsError("Refresh token payload is invalid.")
            
        user = self.user_repo.get_by_username(username)
        if not user or not user.is_active:
            raise UserNotFoundError("User matching session token not found or is inactive.")
            
        new_access_token = security.create_access_token(subject=user.username)
        return {
            "access_token": new_access_token,
            "token_type": "bearer"
        }
