from typing import List, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime

from backend.app.models.worker import Worker
from backend.app.repositories.worker_repository import WorkerRepository
from backend.app.core.exceptions import WorkerNotFoundError

class WorkerService:
    """
    Manages employee profiles, active tracking indicators and movement metrics.
    """
    def __init__(self, db: Session):
        self.db = db
        self.worker_repo = WorkerRepository(db)

    def register_worker(self, worker_data: Dict[str, Any]) -> Worker:
        """
        Creates a new worker registration profile.
        """
        new_worker = Worker(
            id=worker_data["id"],
            name=worker_data.get("name"),
            department=worker_data.get("department"),
            is_active=worker_data.get("is_active", True)
        )
        return self.worker_repo.create(new_worker)

    def get_worker_by_id(self, worker_id: str) -> Worker:
        """
        Retrieves details for a registered employee.
        """
        worker = self.worker_repo.get(worker_id)
        if not worker:
            raise WorkerNotFoundError(f"Worker profile '{worker_id}' not found.")
        return worker

    def list_workers(self, active_only: bool = False) -> List[Worker]:
        """
        Lists registered workers. Can filter for active workers.
        """
        if active_only:
            return self.worker_repo.get_active_workers()
        return self.worker_repo.get_all()

    def update_worker_status(self, worker_id: str, update_data: Dict[str, Any]) -> Worker:
        """
        Updates profile properties for a worker.
        """
        worker = self.get_worker_by_id(worker_id)
        return self.worker_repo.update(worker, update_data)

    def delete_worker(self, worker_id: str) -> Worker:
        """
        Deletes a worker profile.
        """
        self.get_worker_by_id(worker_id)  # Throws 404 if missing
        return self.worker_repo.delete(worker_id)
        
    def record_detection_checkpoint(self, worker_id: str, camera_id: str) -> Worker:
        """
        Registers tracking checkpoints when a worker matches active camera streams.
        """
        return self.worker_repo.update_last_seen(
            worker_id=worker_id,
            camera_id=camera_id,
            timestamp=datetime.utcnow()
        )
