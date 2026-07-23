import os
import sys
import json
from datetime import datetime, timedelta

# Ensure project root is in python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app.database.database import engine, SessionLocal, Base
from backend.app.models.zone import Zone
from backend.app.models.camera import Camera
from backend.app.models.user import User
from backend.app.models.worker import Worker
from backend.app.models.detection import Detection
from backend.app.models.violation import Violation
from backend.app.models.alert import Alert
from backend.app.models.report import Report
from backend.app.core.security import get_password_hash

def seed_database():
    print("Connecting to database and dropping existing tables...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        print("Seeding safety zones...")
        zones = [
            Zone(
                id="Zone_A",
                name="Assembly Area 1",
                description="Low risk assembly line. Helmet and safety vest required.",
                mandatory_ppe='["helmet", "vest"]',
                recommended_ppe='["gloves"]'
            ),
            Zone(
                id="Zone_B",
                name="Machining Shop 2",
                description="Medium risk area. Helmet, vest, safety gloves, and goggles compliance.",
                mandatory_ppe='["helmet", "vest", "gloves", "goggles"]',
                recommended_ppe='["mask"]'
            ),
            Zone(
                id="Zone_C",
                name="Processing hazard zone",
                description="High risk restricted zone. Helmet, vest, gloves, goggles, and safety boots mandatory.",
                mandatory_ppe='["helmet", "vest", "gloves", "goggles", "boots"]',
                recommended_ppe='["face_shield", "mask"]'
            )
        ]
        db.add_all(zones)
        db.commit()
        
        print("Seeding cameras...")
        cameras = [
            Camera(id="cam_01", name="Assembly Dock East", rtsp_url="rtsp://mock-camera-1", location="Loading Dock A", zone_id="Zone_A"),
            Camera(id="cam_02", name="Metal Lathe Section", rtsp_url="rtsp://mock-camera-2", location="Machinery Hall B", zone_id="Zone_B"),
            Camera(id="cam_03", name="Chemical Furnace Feed", rtsp_url="rtsp://mock-camera-3", location="Hazard Area C", zone_id="Zone_C")
        ]
        db.add_all(cameras)
        db.commit()

        print("Seeding workers database roster...")
        workers = [
            Worker(id="Worker_1", name="Alice Smith", department="Assembly", last_seen_camera="cam_01"),
            Worker(id="Worker_2", name="Bob Jones", department="Lathe Operation", last_seen_camera="cam_02"),
            Worker(id="Worker_3", name="Charlie Brown", department="Furnace Ops", last_seen_camera="cam_03"),
            Worker(id="Worker_4", name="Diana Prince", department="Inspection", last_seen_camera="cam_01"),
            Worker(id="Worker_5", name="Evan Wright", department="Logistics", last_seen_camera="cam_02")
        ]
        db.add_all(workers)
        db.commit()

        print("Seeding supervisor user accounts...")
        admin_user = User(
            username="admin",
            email="admin@factory-safety.com",
            password_hash=get_password_hash("admin123"),
            role="Admin"
        )
        manager_user = User(
            username="manager",
            email="safety-manager@factory-safety.com",
            password_hash=get_password_hash("manager123"),
            role="Safety_Manager"
        )
        db.add_all([admin_user, manager_user])
        db.commit()

        print("Seeding historical compliance event logs...")
        now = datetime.utcnow()
        
        # 1. Add some raw detection logs
        detections = []
        for i in range(24):
            time_offset = now - timedelta(hours=i)
            # Alternate worker and status
            w_id = f"Worker_{(i % 5) + 1}"
            status = "SAFE" if i % 4 != 0 else "WARNING" if i % 8 != 0 else "VIOLATION"
            
            det = Detection(
                camera_id=f"cam_0{(i % 3) + 1}",
                worker_id=w_id,
                bbox="[150, 120, 280, 440]",
                status=status,
                equipped_ppe='["helmet", "vest"]' if status == "SAFE" else '["vest"]',
                missing_ppe='[]' if status == "SAFE" else '["helmet"]',
                confidence=0.92,
                timestamp=time_offset
            )
            db.add(det)
            db.flush()
            detections.append(det)

        # 2. Add some violations and alerts
        for idx, d in enumerate(detections):
            if d.status in ["WARNING", "VIOLATION"]:
                violation = Violation(
                    camera_id=d.camera_id,
                    detection_id=d.id,
                    worker_id=d.worker_id,
                    zone_id="Zone_A" if d.camera_id == "cam_01" else "Zone_B" if d.camera_id == "cam_02" else "Zone_C",
                    missing_ppe=d.missing_ppe,
                    compliance_score=85.5,
                    severity=d.status,
                    image_path="",
                    is_resolved=idx % 3 == 0,
                    resolved_by="Safety Officer John" if idx % 3 == 0 else None,
                    resolution_notes="Equipped helmet on spot." if idx % 3 == 0 else None,
                    timestamp=d.timestamp
                )
                db.add(violation)
                db.flush()

                # Trigger alert log
                alert = Alert(
                    violation_id=violation.id,
                    channels_sent="email, slack" if violation.severity == "VIOLATION" else "slack",
                    message=f"[Alert] {violation.severity}: Worker {violation.worker_id} missing helmet on {violation.camera_id}.",
                    status="SENT",
                    timestamp=d.timestamp
                )
                db.add(alert)

        db.commit()
        print("Database populated successfully with mock historical data.")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
