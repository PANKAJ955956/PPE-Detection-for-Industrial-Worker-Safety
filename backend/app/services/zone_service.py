import json
from typing import List, Dict, Any
from sqlalchemy.orm import Session

from backend.app.models.zone import Zone
from backend.app.repositories.zone_repository import ZoneRepository
from backend.app.core.exceptions import ZoneNotFoundError

class ZoneService:
    """
    Orchestrates boundary rules and required compliance lists for industrial sectors.
    """
    def __init__(self, db: Session):
        self.db = db
        self.zone_repo = ZoneRepository(db)

    def create_zone(self, zone_data: Dict[str, Any]) -> Zone:
        """
        Creates a new safety zone with mandatory and recommended PPE criteria.
        """
        # Convert lists to JSON string formats
        mandatory = json.dumps(zone_data.get("mandatory_ppe", []))
        recommended = json.dumps(zone_data.get("recommended_ppe", []))
        
        new_zone = Zone(
            id=zone_data["id"],
            name=zone_data["name"],
            description=zone_data.get("description"),
            mandatory_ppe=mandatory,
            recommended_ppe=recommended
        )
        return self.zone_repo.create(new_zone)

    def get_zone_by_id(self, zone_id: str) -> Zone:
        """
        Retrieves specific zone metadata details.
        """
        zone = self.zone_repo.get(zone_id)
        if not zone:
            raise ZoneNotFoundError(f"Safety zone configuration '{zone_id}' not found.")
        return zone

    def list_zones(self) -> List[Zone]:
        """
        Lists all registered safety zones.
        """
        return self.zone_repo.get_all()

    def update_zone(self, zone_id: str, update_data: Dict[str, Any]) -> Zone:
        """
        Updates rule properties and item lists inside a safety zone.
        """
        zone = self.get_zone_by_id(zone_id)
        
        normalized_updates = {}
        if "name" in update_data:
            normalized_updates["name"] = update_data["name"]
        if "description" in update_data:
            normalized_updates["description"] = update_data["description"]
        if "mandatory_ppe" in update_data:
            normalized_updates["mandatory_ppe"] = json.dumps(update_data["mandatory_ppe"])
        if "recommended_ppe" in update_data:
            normalized_updates["recommended_ppe"] = json.dumps(update_data["recommended_ppe"])
            
        return self.zone_repo.update(zone, normalized_updates)

    def delete_zone(self, zone_id: str) -> Zone:
        """
        Removes a safety zone configuration.
        """
        self.get_zone_by_id(zone_id)  # Throws 404 if missing
        return self.zone_repo.delete(zone_id)
