import json
import logging
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from backend.app.database.database import SessionLocal
from backend.app.models.zone import Zone

logger = logging.getLogger("ppe_detection.rule_engine")

class RuleEngine:
    """
    Evaluates worker protective gear compliance against active zone safety rules.
    Safety Levels:
        SAFE: All mandatory items present.
        WARNING: Exactly 1 mandatory item missing.
        VIOLATION: 2 mandatory items missing in Low/Medium risk zones.
        CRITICAL: 2 or more mandatory items missing in high-risk zones.
    """
    
    @staticmethod
    def load_zone_rules(zone_id: str, db: Session) -> Dict[str, List[str]]:
        """
        Retrieves mandatory and recommended lists for a specific zone from the database.
        """
        try:
            zone = db.query(Zone).filter(Zone.id == zone_id).first()
            if zone:
                mandatory = json.loads(zone.mandatory_ppe)
                recommended = json.loads(zone.recommended_ppe)
                return {
                    "mandatory": [str(i) for i in mandatory],
                    "recommended": [str(i) for i in recommended]
                }
        except Exception as e:
            logger.error(f"Error loading rules for Zone [{zone_id}] from database: {e}")
            
        # Standard defaults if database query fails or is empty
        if zone_id == "Zone_C":
            return {
                "mandatory": ["helmet", "safety_vest", "gloves", "goggles", "safety_boots"],
                "recommended": ["mask", "face_shield"]
            }
        elif zone_id == "Zone_B":
            return {
                "mandatory": ["helmet", "safety_vest", "gloves", "goggles"],
                "recommended": ["mask"]
            }
        else: # Zone_A
            return {
                "mandatory": ["helmet", "safety_vest"],
                "recommended": ["gloves"]
            }

    @classmethod
    def evaluate_worker(cls, worker: Dict[str, Any], zone_id: str, db: Session) -> Dict[str, Any]:
        """
        Runs compliance analysis on a single associated worker record.
        """
        rules = cls.load_zone_rules(zone_id, db)
        mandatory = rules["mandatory"]
        
        detected = worker["detected_ppe"]
        
        # Calculate missing items
        missing = [item for item in mandatory if item not in detected]
        
        # Determine status severity
        if not mandatory:
            status = "SAFE"
        elif len(missing) == 0:
            status = "SAFE"
        elif len(missing) == 1:
            status = "WARNING"
        else:
            status = "CRITICAL" if zone_id in ["Zone_C"] else "VIOLATION"
            
        # Calculate compliance score
        total_rules = len(mandatory)
        score = 100.0
        if total_rules > 0:
            score = round(((total_rules - len(missing)) / total_rules) * 100.0, 1)

        return {
            "worker_id": worker["worker_id"],
            "bbox": worker["bbox"],
            "detected": detected,
            "missing": missing,
            "status": status,
            "compliance_score": score
        }
