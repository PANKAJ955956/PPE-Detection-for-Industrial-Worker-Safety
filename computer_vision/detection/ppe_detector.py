import logging
from typing import Dict, List, Any, Tuple
import numpy as np
from computer_vision.detection.model_loader import ModelLoader

logger = logging.getLogger("ppe_detection.ppe_detector")

# Custom fine-tuned dataset class map template
# Match custom indices or strings depending on trained classes
CUSTOM_CLASS_NAMES = {
    0: "person",
    1: "helmet",
    2: "no_helmet",
    3: "safety_vest",
    4: "no_vest",
    5: "gloves",
    6: "no_gloves",
    7: "goggles",
    8: "no_goggles",
    9: "safety_boots",
    10: "no_boots",
    11: "face_shield",
    12: "mask"
}

class PPEDetector:
    """
    Interfaces with Cached YOLO weights to extract bounding box coordinates,
    confidence metrics, and object classes.
    """
    def __init__(self):
        self.loader = ModelLoader()

    def detect_objects(self, frame: np.ndarray, conf_threshold: float = 0.45) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], bool]:
        """
        Runs object detection on the frame.
        Returns:
            persons: List of detected person bboxes.
            ppe: List of detected protective gear bboxes.
            ppe_configured: Flag indicating if custom fine-tuned weights were used.
        """
        model, ppe_configured = self.loader.get_model()
        
        persons = []
        ppe = []
        
        # Run inference
        results = model(frame, conf=conf_threshold, verbose=False)
        detections = results[0]
        
        if detections.boxes is not None:
            for box in detections.boxes:
                coords = box.xyxy[0].tolist()  # [x1, y1, x2, y2]
                conf = float(box.conf[0])
                cls_id = int(box.cls[0])
                
                # Check mode
                if ppe_configured:
                    cls_name = CUSTOM_CLASS_NAMES.get(cls_id, f"class_{cls_id}")
                    if cls_name == "person":
                        persons.append({
                            "bbox": coords,
                            "confidence": conf
                        })
                    else:
                        ppe.append({
                            "class": cls_name,
                            "bbox": coords,
                            "confidence": conf
                        })
                else:
                    # COCO Person index is 0 in standard YOLO models
                    if cls_id == 0:
                        persons.append({
                            "bbox": coords,
                            "confidence": conf
                        })
                        
        return persons, ppe, ppe_configured
