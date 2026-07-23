import os
import cv2
import json
import logging
import uuid
import numpy as np
from datetime import datetime
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from backend.app.config.config import settings
from backend.app.services.cv_service import CVService
from backend.app.services.alert_service import AlertService
from backend.app.services.worker_service import WorkerService
from backend.app.models.detection import Detection
from backend.app.models.violation import Violation
from backend.app.repositories.detection_repository import DetectionRepository  # We can implement this locally or standard session queries
from backend.app.repositories.violation_repository import ViolationRepository

logger = logging.getLogger("ppe_detection.detection_service")

class DetectionService:
    """
    Coordinates frame inference pipeline execution.
    Saves image frames, logs compliance items, registers checkpoints, and schedules alerts.
    """
    def __init__(self, db: Session, model_path: Optional[str] = None):
        self.db = db
        self.cv_service = CVService(model_path=model_path)
        self.alert_service = AlertService(db)
        self.worker_service = WorkerService(db)
        self.violation_repo = ViolationRepository(db)

    def process_camera_frame(
        self,
        frame: np.ndarray,
        camera_id: str,
        zone_id: str,
        polygon_zone: Optional[List[List[int]]] = None
    ) -> Dict[str, Any]:
        """
        Processes a single video feed frame.
        Performs inference, database persistence, and triggers notifications.
        """
        # Run CV and compliance checks
        pipeline_output = self.cv_service.process_frame(
            frame=frame,
            zone_id=zone_id,
            polygon_zone=polygon_zone
        )
        
        compliance = pipeline_output["compliance"]
        workers_results = compliance["workers"]
        
        saved_violations_records = []
        
        # Save violation frame if compliance fails
        has_violations = compliance["status"] in ["WARNING", "VIOLATION", "CRITICAL"]
        violation_image_path = None
        
        if has_violations:
            violation_image_path = self._save_frame_file(frame, compliance, camera_id)

        # Process each monitored worker in the frame
        for w_data in workers_results:
            w_id = w_data["worker_id"]
            status = w_data["status"]
            bbox_str = json.dumps(w_data["bbox"])
            missing = w_data["missing"]
            equipped = w_data["equipped"]
            
            # 1. Update worker checkpoint position
            try:
                self.worker_service.record_detection_checkpoint(w_id, camera_id)
            except Exception as e:
                logger.warning(f"Could not record check-in checkpoint for worker {w_id}: {e}")

            # 2. Add raw detection event row
            detection_log = Detection(
                camera_id=camera_id,
                worker_id=w_id,
                bbox=bbox_str,
                status=status,
                equipped_ppe=json.dumps(equipped),
                missing_ppe=json.dumps(missing),
                confidence=1.0,  # Combined target confidence
                timestamp=datetime.utcnow()
            )
            self.db.add(detection_log)
            self.db.flush()  # Flushes to obtain detection_log.id

            # 3. Handle compliance failures (Violations log)
            if status in ["WARNING", "VIOLATION", "CRITICAL"]:
                violation_log = Violation(
                    camera_id=camera_id,
                    detection_id=detection_log.id,
                    worker_id=w_id,
                    zone_id=zone_id,
                    missing_ppe=json.dumps(missing),
                    compliance_score=compliance["compliance_score"],
                    severity=w_data["severity"],
                    image_path=violation_image_path,
                    is_resolved=False,
                    timestamp=datetime.utcnow()
                )
                self.db.add(violation_log)
                self.db.flush()
                
                saved_violations_records.append(violation_log)
                
        # Commit database transactions
        try:
            self.db.commit()
        except Exception as db_err:
            self.db.rollback()
            logger.error(f"Failed to save detection database logs: {db_err}")
            raise db_err

        # Dispatch alerts asynchronously outside lock transaction scope
        for violation in saved_violations_records:
            try:
                self.alert_service.dispatch_alert(violation, image_path=violation_image_path)
            except Exception as alert_err:
                logger.error(f"Failed to dispatch safety warning alert: {alert_err}")

        # Render overlays on frame for visualization
        annotated_frame = self.cv_service.draw_annotations(
            frame=frame,
            compliance_results=compliance,
            polygon_zone=polygon_zone
        )

        return {
            "compliance": compliance,
            "annotated_frame": annotated_frame,
            "image_path": violation_image_path
        }

    def _save_frame_file(self, frame: np.ndarray, compliance: Dict[str, Any], camera_id: str) -> str:
        """
        Saves the image frame to the configured data folder.
        Returns the relative file URL.
        """
        upload_dir = "data/uploads"
        os.makedirs(upload_dir, exist_ok=True)
        
        file_uuid = str(uuid.uuid4())
        filename = f"violation_{camera_id}_{file_uuid}.jpg"
        file_path = os.path.join(upload_dir, filename)
        
        # Write image using OpenCV
        try:
            cv2.imwrite(file_path, frame)
            # Return relative path for web static file access
            return f"static/uploads/{filename}"
        except Exception as e:
            logger.error(f"Could not save frame file image to disk: {e}")
            return ""
