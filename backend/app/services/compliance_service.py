import json
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from backend.app.repositories.zone_repository import ZoneRepository

DEFAULT_ZONE_RULES = {
    "Zone_A": {"mandatory": ["helmet", "vest"], "recommended": ["gloves"]},
    "Zone_B": {"mandatory": ["helmet", "vest", "gloves", "goggles"], "recommended": ["mask"]},
    "Zone_C": {"mandatory": ["helmet", "vest", "gloves", "goggles", "boots"], "recommended": ["mask", "face_shield"]}
}

def calculate_overlap_ratio(person_bbox: List[float], ppe_bbox: List[float]) -> float:
    """
    Computes overlap ratio: intersection_area / ppe_bbox_area
    Determines if a PPE item is contained within the person's bounding box.
    Bboxes format: [x1, y1, x2, y2]
    """
    x1 = max(person_bbox[0], ppe_bbox[0])
    y1 = max(person_bbox[1], ppe_bbox[1])
    x2 = min(person_bbox[2], ppe_bbox[2])
    y2 = min(person_bbox[3], ppe_bbox[3])

    if x2 <= x1 or y2 <= y1:
        return 0.0

    intersection_area = (x2 - x1) * (y2 - y1)
    ppe_area = (ppe_bbox[2] - ppe_bbox[0]) * (ppe_bbox[3] - ppe_bbox[1])

    if ppe_area <= 0.0:
        return 0.0

    return intersection_area / ppe_area

class ComplianceService:
    def __init__(self, db: Optional[Session] = None):
        self.db = db
        self.zone_repo = ZoneRepository(db) if db else None

    def get_rules_for_zone(self, zone_id: str) -> Dict[str, List[str]]:
        """
        Loads safety compliance rules for a zone from the database,
        falling back to hardcoded defaults if not configured.
        """
        if self.zone_repo:
            zone = self.zone_repo.get(zone_id)
            if zone:
                try:
                    return {
                        "mandatory": json.loads(zone.mandatory_ppe),
                        "recommended": json.loads(zone.recommended_ppe)
                    }
                except Exception:
                    pass
        return DEFAULT_ZONE_RULES.get(zone_id, DEFAULT_ZONE_RULES["Zone_A"])

    def evaluate_compliance(self, detections: Dict[str, Any], zone_id: str = "Zone_A") -> Dict[str, Any]:
        """
        Evaluates detection bounding boxes against zone rules to classify worker compliance.
        Detections payload format:
        {
            "persons": [{"track_id": "Worker_1", "bbox": [x1, y1, x2, y2]}, ...],
            "ppe": [{"class": "helmet", "bbox": [x1, y1, x2, y2], "confidence": 0.85}, ...]
        }
        """
        rules = self.get_rules_for_zone(zone_id)
        mandatory_items = rules.get("mandatory", [])
        
        workers_results = []
        persons = detections.get("persons", [])
        ppe_list = detections.get("ppe", [])
        
        for person in persons:
            p_bbox = person["bbox"]
            p_id = person["track_id"]
            
            # Identify which PPE items belong to this worker using spatial overlap
            worker_ppe = []
            for ppe in ppe_list:
                overlap = calculate_overlap_ratio(p_bbox, ppe["bbox"])
                # Bounding box overlap threshold
                if overlap >= 0.35:
                    worker_ppe.append(ppe)
            
            equipped_classes = {item["class"] for item in worker_ppe}
            
            # Normalize class names and handle negative classes
            # E.g., if 'no_helmet' is detected, treat helmet as missing
            final_equipped = []
            
            if "helmet" in equipped_classes and "no_helmet" not in equipped_classes:
                final_equipped.append("helmet")
            if "vest" in equipped_classes and "no_vest" not in equipped_classes:
                final_equipped.append("vest")
            if "gloves" in equipped_classes:
                final_equipped.append("gloves")
            if "goggles" in equipped_classes:
                final_equipped.append("goggles")
            if "mask" in equipped_classes:
                final_equipped.append("mask")
            if "boots" in equipped_classes or "safety_shoes" in equipped_classes:
                final_equipped.append("boots")
            if "face_shield" in equipped_classes:
                final_equipped.append("face_shield")

            # Determine missing mandatory equipment
            missing_mandatory = [item for item in mandatory_items if item not in final_equipped]
            
            # Apply compliance status levels: SAFE, WARNING, VIOLATION, CRITICAL
            status = "SAFE"
            severity = "INFO"
            
            if len(missing_mandatory) == 1:
                status = "WARNING"
                severity = "WARNING"
            elif len(missing_mandatory) >= 2:
                status = "VIOLATION"
                severity = "VIOLATION"
                # Hazard escalation logic
                if zone_id in ["Zone_B", "Zone_C"]:
                    status = "CRITICAL"
                    severity = "CRITICAL"
                    
            workers_results.append({
                "worker_id": p_id,
                "bbox": p_bbox,
                "status": status,
                "severity": severity,
                "equipped": final_equipped,
                "missing": missing_mandatory,
                "zone_id": zone_id
            })
            
        # Compute summary scores
        total_workers = len(workers_results)
        safe_workers = sum(1 for w in workers_results if w["status"] == "SAFE")
        compliance_score = (safe_workers / total_workers * 100.0) if total_workers > 0 else 100.0
        
        # Determine aggregate status
        agg_status = "SAFE"
        if any(w["status"] == "CRITICAL" for w in workers_results):
            agg_status = "CRITICAL"
        elif any(w["status"] == "VIOLATION" for w in workers_results):
            agg_status = "VIOLATION"
        elif any(w["status"] == "WARNING" for w in workers_results):
            agg_status = "WARNING"

        return {
            "workers": workers_results,
            "total_count": total_workers,
            "safe_count": safe_workers,
            "compliance_score": round(compliance_score, 1),
            "status": agg_status,
            "zone_id": zone_id
        }
