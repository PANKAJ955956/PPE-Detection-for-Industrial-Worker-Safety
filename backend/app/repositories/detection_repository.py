from sqlalchemy.orm import Session
from backend.app.models.detection import Detection
from backend.app.repositories.base_repository import BaseRepository

class DetectionRepository(BaseRepository[Detection]):
    def __init__(self, db: Session):
        super().__init__(Detection, db)
