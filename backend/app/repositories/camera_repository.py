from typing import List
from sqlalchemy.orm import Session
from backend.app.models.camera import Camera
from backend.app.repositories.base_repository import BaseRepository

class CameraRepository(BaseRepository[Camera]):
    def __init__(self, db: Session):
        super().__init__(Camera, db)

    def get_active_cameras(self) -> List[Camera]:
        """
        Retrieves all cameras currently configured to capture feeds.
        """
        return self.db.query(Camera).filter(Camera.is_active == True).all()

    def get_by_zone(self, zone_id: str) -> List[Camera]:
        """
        Retrieves cameras mapped to a specific safety zone.
        """
        return self.db.query(Camera).filter(Camera.zone_id == zone_id).all()
