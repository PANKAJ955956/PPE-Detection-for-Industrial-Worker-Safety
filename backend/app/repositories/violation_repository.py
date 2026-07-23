from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import datetime
from backend.app.models.violation import Violation
from backend.app.repositories.base_repository import BaseRepository

class ViolationRepository(BaseRepository[Violation]):
    def __init__(self, db: Session):
        super().__init__(Violation, db)

    def get_by_severity(self, severity: str, skip: int = 0, limit: int = 100) -> List[Violation]:
        """
        Retrieves violations matching a specific severity flag.
        """
        return self.db.query(Violation).filter(Violation.severity == severity).offset(skip).limit(limit).all()

    def get_by_camera(self, camera_id: str) -> List[Violation]:
        """
        Retrieves safety incidents registered by a particular camera.
        """
        return self.db.query(Violation).filter(Violation.camera_id == camera_id).all()

    def get_unresolved(self) -> List[Violation]:
        """
        Retrieves all unresolved safety issues requiring intervention.
        """
        return self.db.query(Violation).filter(Violation.is_resolved == False).all()

    def get_by_date_range(self, start: datetime, end: datetime) -> List[Violation]:
        """
        Queries database records spanning a specific timeframe.
        """
        return self.db.query(Violation).filter(
            Violation.timestamp >= start,
            Violation.timestamp <= end
        ).all()
        
    def get_violations_count_by_date(self, start: datetime, end: datetime) -> int:
        """
        Counts violations recorded in the database during the selected interval.
        """
        return self.db.query(Violation).filter(
            Violation.timestamp >= start,
            Violation.timestamp <= end
        ).count()
