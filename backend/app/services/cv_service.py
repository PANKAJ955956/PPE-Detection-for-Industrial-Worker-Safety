import os
import cv2
import numpy as np
import logging
from typing import Dict, Any, List, Tuple, Optional
from ultralytics import YOLO

from backend.app.config.config import settings
from backend.app.services.tracking_service import TrackingService
from backend.app.services.compliance_service import ComplianceService

logger = logging.getLogger("ppe_detection.cv_service")

# Class ID mapping based on YOLOv11 dataset specifications
# 0: person, 1: helmet, 2: no_helmet, 3: vest, 4: no_vest, 5: gloves, 6: goggles, 7: mask, 8: boots
CLASS_NAMES = {
    0: "person",
    1: "helmet",
    2: "no_helmet",
    3: "vest",
    4: "no_vest",
    5: "gloves",
    6: "goggles",
    7: "mask",
    8: "boots",
    9: "face_shield"
}

class CVService:
    """
    Manages loading of YOLOv11 model weights, runs object detection,
    performs polygon zone tests, and renders safety status overlays.
    """
    def __init__(self, model_path: Optional[str] = None):
        self.model_path = model_path or settings.YOLO_MODEL_PATH
        self.tracker = TrackingService(max_missed_frames=settings.TRACKER_MAX_MISSED_FRAMES)
        self.compliance_engine = ComplianceService()
        self.model = None
        self._load_model()

    def _load_model(self) -> None:
        """
        Loads the YOLOv11 model into memory.
        If file doesn't exist, fine-tunes from base model or alerts.
        """
        try:
            if not os.path.exists(self.model_path) and self.model_path == "yolo11n.pt":
                logger.warning(f"Weights file {self.model_path} not found. Ingesting base yolo11n.pt from Ultralytics.")
                self.model = YOLO("yolo11n.pt")
            else:
                logger.info(f"Loading YOLOv11 weights from {self.model_path}")
                self.model = YOLO(self.model_path)
            
            # Transfer model to GPU/CPU according to configurations
            self.model.to(settings.INFERENCE_DEVICE)
        except Exception as e:
            logger.error(f"Failed to load YOLOv11 model: {e}")
            raise RuntimeError(f"YOLOv11 Initialization Failure: {e}")

    def is_inside_polygon(self, bbox: List[float], polygon: List[List[int]]) -> bool:
        """
        Checks if a worker is inside a designated zone polygon.
        Uses the bottom center of the bounding box as the point of reference.
        """
        if not polygon:
            return True
            
        x_center = (bbox[0] + bbox[2]) / 2.0
        y_bottom = bbox[3]  # Focus on the foot location of the worker
        
        point = (float(x_center), float(y_bottom))
        poly_array = np.array(polygon, dtype=np.int32)
        
        # cv2.pointPolygonTest returns positive values for points inside, 0 on boundary, negative outside
        result = cv2.pointPolygonTest(poly_array, point, False)
        return result >= 0

    def process_frame(
        self,
        frame: np.ndarray,
        zone_id: str = "Zone_A",
        polygon_zone: Optional[List[List[int]]] = None
    ) -> Dict[str, Any]:
        """
        Runs full CV pipeline on a single image frame.
        1. YOLO inference
        2. Parsing coordinates
        3. Sorting persons and tracker updates
        4. Polygon filtering
        5. PPE compliance matching
        """
        if self.model is None:
            raise RuntimeError("YOLO model not loaded.")

        h, w, _ = frame.shape
        
        # Run inference
        results = self.model(
            frame,
            conf=settings.CONFIDENCE_THRESHOLD,
            iou=settings.NMS_IOU_THRESHOLD,
            verbose=False
        )
        
        detections = results[0]
        
        raw_persons = []
        raw_ppe = []
        
        # Parse detections
        if detections.boxes is not None:
            for box in detections.boxes:
                coords = box.xyxy[0].tolist()  # [x1, y1, x2, y2]
                conf = float(box.conf[0])
                cls_id = int(box.cls[0])
                cls_name = CLASS_NAMES.get(cls_id, f"class_{cls_id}")
                
                if cls_name == "person":
                    raw_persons.append(coords)
                else:
                    raw_ppe.append({
                        "class": cls_name,
                        "bbox": coords,
                        "confidence": conf
                    })
        
        # Run tracking on detected persons
        tracked_workers = self.tracker.track_workers(raw_persons)
        
        # Filter workers and PPE based on restricted area polygon
        filtered_workers = []
        for w_obj in tracked_workers:
            if self.is_inside_polygon(w_obj["bbox"], polygon_zone):
                filtered_workers.append(w_obj)
                
        # We only keep PPE boxes that fall in/near the active workers in the polygon
        filtered_ppe = []
        for ppe_obj in raw_ppe:
            if polygon_zone is None or self.is_inside_polygon(ppe_obj["bbox"], polygon_zone):
                filtered_ppe.append(ppe_obj)
                
        # Structure payload for compliance evaluation
        compliance_input = {
            "persons": filtered_workers,
            "ppe": filtered_ppe
        }
        
        # Run safety engine compliance analysis
        compliance_results = self.compliance_engine.evaluate_compliance(compliance_input, zone_id=zone_id)
        
        return {
            "compliance": compliance_results,
            "raw_detections": compliance_input
        }

    def draw_annotations(
        self,
        frame: np.ndarray,
        compliance_results: Dict[str, Any],
        polygon_zone: Optional[List[List[int]]] = None
    ) -> np.ndarray:
        """
        Draws colored bounding boxes and status text overlays on the image frame.
        Green: SAFE
        Orange/Yellow: WARNING
        Red: VIOLATION/CRITICAL
        """
        annotated_frame = frame.copy()
        
        # Draw the restricted area polygon boundary
        if polygon_zone:
            poly_points = np.array(polygon_zone, dtype=np.int32)
            cv2.polylines(annotated_frame, [poly_points], isClosed=True, color=(255, 0, 255), thickness=2)
            cv2.putText(
                annotated_frame,
                "Restricted Zone Area",
                (polygon_zone[0][0], max(15, polygon_zone[0][1] - 5)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 0, 255),
                1
            )
            
        # Draw each tracked worker
        for worker in compliance_results.get("workers", []):
            bbox = [int(v) for v in worker["bbox"]]
            status = worker["status"]
            worker_id = worker["worker_id"]
            missing = worker["missing"]
            
            # Select color based on compliance safety levels
            if status == "SAFE":
                color = (0, 255, 0)      # Green
            elif status == "WARNING":
                color = (0, 165, 255)    # Orange
            else:
                color = (0, 0, 255)      # Red (Violation / Critical)
                
            # Draw person bounding box
            cv2.rectangle(annotated_frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), color, 2)
            
            # Render tag
            tag = f"{worker_id} ({status})"
            if missing:
                tag += f" | Missing: {', '.join(missing)}"
                
            # Draw label background
            (w_text, h_text), _ = cv2.getTextSize(tag, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
            cv2.rectangle(
                annotated_frame,
                (bbox[0], max(0, bbox[1] - h_text - 6)),
                (bbox[0] + w_text + 10, bbox[1]),
                color,
                -1
            )
            
            # Put label text
            cv2.putText(
                annotated_frame,
                tag,
                (bbox[0] + 5, bbox[1] - 3),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.4,
                (255, 255, 255),
                1
            )
            
        # Render aggregate screen metrics overlay (top-left)
        score = compliance_results.get("compliance_score", 100.0)
        overall_status = compliance_results.get("status", "SAFE")
        
        cv2.rectangle(annotated_frame, (10, 10), (320, 85), (0, 0, 0), -1)
        cv2.rectangle(annotated_frame, (10, 10), (320, 85), (255, 255, 255), 1)
        
        status_color = (0, 255, 0) if overall_status == "SAFE" else (0, 165, 255) if overall_status == "WARNING" else (0, 0, 255)
        
        cv2.putText(annotated_frame, f"Compliance Score: {score}%", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
        cv2.putText(annotated_frame, f"Site Status: {overall_status}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.55, status_color, 2)
        cv2.putText(annotated_frame, f"Workers Monitored: {compliance_results.get('total_count', 0)}", (20, 72), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
        
        return annotated_frame
