from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import datetime
from backend.app.models.worker import Worker
from backend.app.repositories.base_repository import BaseRepository

class WorkerRepository(BaseRepository[Worker]):
    def __init__(self, db: Session):
        super().__init__(Worker, db)

    def get_active_workers(self) -> List[Worker]:
        """
        Retrieves workers registered on site who are currently marked active.
        """
        return self.db.query(Worker).filter(Worker.is_active == True).all()

    def update_last_seen(self, worker_id: str, camera_id: str, timestamp: Optional[datetime] = None) -> Worker:
        """
        Registers location tracking checkpoints dynamically upon frame matches.
        """
        if timestamp is None:
            timestamp = datetime.utcnow()
            
        worker = self.get(worker_id)
        if not worker:
            worker = Worker(id=worker_id, last_seen_camera=camera_id, last_seen_time=timestamp)
            self.create(worker)
        else:
            worker.last_seen_camera = camera_id
            worker.last_seen_time = timestamp
            self.db.commit()
            self.db.refresh(worker)
        return worker
