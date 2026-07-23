from typing import Optional
from sqlalchemy.orm import Session
from backend.app.models.user import User
from backend.app.repositories.base_repository import BaseRepository

class UserRepository(BaseRepository[User]):
    def __init__(self, db: Session):
        super().__init__(User, db)

    def get_by_username(self, username: str) -> Optional[User]:
        """
        Retrieves user account matching the exact username.
        """
        return self.db.query(User).filter(User.username == username).first()

    def get_by_email(self, email: str) -> Optional[User]:
        """
        Retrieves user account matching the exact email.
        """
        return self.db.query(User).filter(User.email == email).first()
