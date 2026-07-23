from typing import List
from sqlalchemy.orm import Session
from backend.app.models.alert import Alert
from backend.app.repositories.base_repository import BaseRepository

class AlertRepository(BaseRepository[Alert]):
    def __init__(self, db: Session):
        super().__init__(Alert, db)

    def get_by_status(self, status: str) -> List[Alert]:
        """
        Retrieves alert notifications filtered by status.
        """
        return self.db.query(Alert).filter(Alert.status == status).all()

    def get_recent_alerts(self, limit: int = 50) -> List[Alert]:
        """
        Queries recent alert dispatches.
        """
        return self.db.query(Alert).order_by(Alert.timestamp.desc()).limit(limit).all()
