from typing import List, Dict, Any
from sqlalchemy.orm import Session

from backend.app.models.camera import Camera
from backend.app.repositories.camera_repository import CameraRepository
from backend.app.repositories.zone_repository import ZoneRepository
from backend.app.core.exceptions import CameraNotFoundError, ZoneNotFoundError

class CameraService:
    """
    Orchestrates configurations and CRUD states for CCTV monitoring nodes.
    """
    def __init__(self, db: Session):
        self.db = db
        self.camera_repo = CameraRepository(db)
        self.zone_repo = ZoneRepository(db)

    def register_camera(self, camera_data: Dict[str, Any]) -> Camera:
        """
        Creates a new CCTV node mapping to an active safety zone.
        """
        zone_id = camera_data.get("zone_id")
        if not self.zone_repo.get(zone_id):
            raise ZoneNotFoundError(f"Safety zone '{zone_id}' does not exist.")
            
        new_cam = Camera(
            id=camera_data["id"],
            name=camera_data["name"],
            rtsp_url=camera_data["rtsp_url"],
            location=camera_data.get("location"),
            zone_id=zone_id,
            is_active=camera_data.get("is_active", True)
        )
        return self.camera_repo.create(new_cam)

    def get_camera_by_id(self, camera_id: str) -> Camera:
        """
        Retrieves camera configuration details.
        """
        camera = self.camera_repo.get(camera_id)
        if not camera:
            raise CameraNotFoundError(f"Camera configuration '{camera_id}' not found.")
        return camera

    def list_cameras(self, active_only: bool = False) -> List[Camera]:
        """
        Lists all cameras. Can filter for active-only streams.
        """
        if active_only:
            return self.camera_repo.get_active_cameras()
        return self.camera_repo.get_all()

    def update_camera(self, camera_id: str, update_data: Dict[str, Any]) -> Camera:
        """
        Modifies properties of an existing camera stream.
        """
        camera = self.get_camera_by_id(camera_id)
        
        # Verify zone_id update constraints if modified
        zone_id = update_data.get("zone_id")
        if zone_id and not self.zone_repo.get(zone_id):
            raise ZoneNotFoundError(f"Safety zone '{zone_id}' does not exist.")
            
        return self.camera_repo.update(camera, update_data)

    def delete_camera(self, camera_id: str) -> Camera:
        """
        Removes a camera setup configuration permanently from the registry.
        """
        camera = self.get_camera_by_id(camera_id)
        return self.camera_repo.delete(camera_id)
