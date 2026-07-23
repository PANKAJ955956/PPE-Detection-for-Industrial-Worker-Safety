import time
import json
import logging
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from backend.app.database.database import SessionLocal
from backend.app.models.violation import Violation
from backend.app.models.detection import Detection
from backend.app.services.alert_service import AlertService

logger = logging.getLogger("ppe_detection.violation_manager")

class ViolationManager:
    """
    Manages active violations tracking state, event lifecycles, and DB logging.
    Prevents duplicate database inserts and spammed notifications using cooldown intervals.
    """
    def __init__(self, cooldown_seconds: float = 3.0):
        self.cooldown_seconds = cooldown_seconds
        
        # Maps worker_id -> violation state details
        self.active_incidents: Dict[str, Dict[str, Any]] = {}

    def process_compliance(
        self,
        compliance_results: Dict[str, Any],
        camera_id: str,
        zone_id: str,
        db: Session
    ) -> None:
        """
        Processes safety status results of all workers in a frame.
        Inserts new persistent violations into database tables after the cooldown.
        """
        current_time = time.time()
        active_worker_ids = set()
        
        for w in compliance_results.get("workers", []):
            w_id = w["worker_id"]
            status = w["status"]
            missing_items = w["missing"]
            score = w["compliance_score"]
            bbox = w["bbox"]
            
            active_worker_ids.add(w_id)
            
            if status in ["WARNING", "VIOLATION", "CRITICAL"]:
                # If new incident detected
                if w_id not in self.active_incidents:
                    self.active_incidents[w_id] = {
                        "start_time": current_time,
                        "last_seen": current_time,
                        "status": "DETECTED",
                        "severity": status,
                        "missing": missing_items,
                        "score": score,
                        "bbox": bbox,
                        "logged": False
                    }
                    logger.info(f"Compliance incident DETECTED for {w_id} (Missing: {missing_items})")
                else:
                    # Update active incident presence
                    incident = self.active_incidents[w_id]
                    incident["last_seen"] = current_time
                    incident["bbox"] = bbox
                    incident["score"] = score
                    incident["missing"] = missing_items
                    incident["severity"] = status
                    
                    # Check if cooldown has expired to escalate from DETECTED -> ACTIVE
                    duration = current_time - incident["start_time"]
                    if duration >= self.cooldown_seconds and not incident["logged"]:
                        incident["status"] = "ACTIVE"
                        incident["logged"] = True
                        
                        # Log to database
                        self._log_violation_to_db(w_id, incident, camera_id, zone_id, db)
            else:
                # Worker is SAFE, resolve active incident tracking if present
                if w_id in self.active_incidents:
                    logger.info(f"Worker {w_id} has resolved compliance issues (SAFE). Cleaning active tracking.")
                    self.active_incidents.pop(w_id)

        # Clean up stale active incidents for workers who left the frame
        for w_id in list(self.active_incidents.keys()):
            if w_id not in active_worker_ids:
                # Allow a short buffer before dropping track
                if current_time - self.active_incidents[w_id]["last_seen"] > 4.0:
                    logger.info(f"Worker {w_id} left frame. Dropping active compliance tracking.")
                    self.active_incidents.pop(w_id)

    def _log_violation_to_db(
        self,
        worker_id: str,
        incident: Dict[str, Any],
        camera_id: str,
        zone_id: str,
        db: Session
    ) -> None:
        """
        Saves a persistent Violation and Detection record to the database
        and dispatches notifications through configured alert services.
        """
        try:
            logger.info(f"Logging persistent compliance VIOLATION to database for {worker_id}...")
            
            # 1. Save raw Detection row
            raw_detection = Detection(
                camera_id=camera_id,
                worker_id=worker_id,
                bbox=json.dumps(incident["bbox"]),
                status=incident["severity"],
                equipped_ppe="[]",  # Associated matches can be logged if needed
                missing_ppe=json.dumps(incident["missing"]),
                confidence=0.90
            )
            db.add(raw_detection)
            db.flush()  # Populates raw_detection.id
            
            # 2. Save Violation row
            violation = Violation(
                camera_id=camera_id,
                detection_id=raw_detection.id,
                worker_id=worker_id,
                zone_id=zone_id,
                missing_ppe=json.dumps(incident["missing"]),
                compliance_score=incident["score"],
                severity=incident["severity"],
                is_resolved=False
            )
            db.add(violation)
            db.commit()
            
            # 3. Dispatch Alerts
            alert_service = AlertService(db)
            alert_msg = f"[Safety Alert] {incident['severity']}: Worker {worker_id} at Camera {camera_id} (Zone {zone_id}) is missing: {', '.join(incident['missing'])}."
            alert_service.send_alert(violation_id=violation.id, message=alert_msg)
            logger.info(f"Database logs and alert dispatches finalized for {worker_id}.")
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to log safety violation to database: {e}")
