from sqlalchemy.orm import Session
from backend.app.models.zone import Zone
from backend.app.repositories.base_repository import BaseRepository

class ZoneRepository(BaseRepository[Zone]):
    def __init__(self, db: Session):
        super().__init__(Zone, db)
