import logging
from typing import List, Dict, Any

logger = logging.getLogger("ppe_detection.ppe_association")

class PPEAssociation:
    """
    Associates detected PPE bounding boxes to corresponding worker (person) boxes.
    Uses spatial overlap and vertical position checks (head, torso, feet) to match.
    """
    
    @staticmethod
    def get_overlap_ratio(person_bbox: List[float], ppe_bbox: List[float]) -> float:
        """
        Calculates the ratio of the PPE box area that intersects with the person box.
        """
        px1, py1, px2, py2 = person_bbox
        x1, y1, x2, y2 = ppe_bbox
        
        # Calculate intersection coords
        ix1 = max(px1, x1)
        iy1 = max(py1, y1)
        ix2 = min(px2, x2)
        iy2 = min(py2, y2)
        
        if ix2 <= ix1 or iy2 <= iy1:
            return 0.0
            
        intersection_area = (ix2 - ix1) * (iy2 - iy1)
        ppe_area = (x2 - x1) * (y2 - y1)
        
        if ppe_area <= 0:
            return 0.0
            
        return intersection_area / ppe_area

    @classmethod
    def associate_ppe(cls, workers: List[Dict[str, Any]], ppe_detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Links PPE bounding boxes to workers.
        Returns:
            List of associated workers:
            [
                {
                    "worker_id": "Worker_001",
                    "bbox": [x1, y1, x2, y2],
                    "detected_ppe": ["helmet", "safety_vest"],
                    "missing_ppe": []  # Resolved later by rule engine
                },
                ...
            ]
        """
        associated_workers = []
        
        for worker in workers:
            w_id = worker["track_id"]
            w_bbox = worker["bbox"]
            w_h = w_bbox[3] - w_bbox[1]
            
            detected_ppe = []
            
            for ppe in ppe_detections:
                ppe_class = ppe["class"]
                ppe_bbox = ppe["bbox"]
                
                # Check spatial overlap ratio
                overlap = cls.get_overlap_ratio(w_bbox, ppe_bbox)
                if overlap >= 0.35:
                    # Check spatial height regions for validation
                    ppe_y_center = (ppe_bbox[1] + ppe_bbox[3]) / 2.0
                    relative_y = (ppe_y_center - w_bbox[1]) / w_h if w_h > 0 else 0.5
                    
                    is_valid = True
                    # Helmet, goggles, mask, face shield must be in top 30% of worker height
                    if ppe_class in ["helmet", "goggles", "mask", "face_shield", "no_helmet", "no_goggles"] and relative_y > 0.35:
                        is_valid = False
                        
                    # Safety vest, no_vest must be in middle region (15% to 75%)
                    if ppe_class in ["safety_vest", "no_vest"] and (relative_y < 0.10 or relative_y > 0.80):
                        is_valid = False
                        
                    # Boots must be in bottom 35% of worker height
                    if ppe_class in ["safety_boots", "no_boots"] and relative_y < 0.60:
                        is_valid = False
                        
                    if is_valid:
                        # Clean class name if they are "no_" equivalents
                        clean_class = ppe_class
                        if ppe_class.startswith("no_"):
                            # This means the detector specifically detected the ABSENCE of this item
                            # We can skip adding it to detected_ppe
                            continue
                            
                        # Standardize name mapping
                        if clean_class == "vest":
                            clean_class = "safety_vest"
                        elif clean_class == "boots":
                            clean_class = "safety_boots"
                            
                        if clean_class not in detected_ppe:
                            detected_ppe.append(clean_class)
                            
            associated_workers.append({
                "worker_id": w_id,
                "bbox": w_bbox,
                "detected_ppe": detected_ppe,
                "missing_ppe": []  # Handled by zone rules engine
            })
            
        return associated_workers
