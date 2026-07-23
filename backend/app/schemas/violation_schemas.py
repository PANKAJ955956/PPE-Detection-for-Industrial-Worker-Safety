from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class ViolationResolve(BaseModel):
    resolved_by: str = Field(..., max_length=50)
    resolution_notes: str = Field(..., min_length=5)

class ViolationOut(BaseModel):
    id: int
    camera_id: str
    detection_id: Optional[int]
    worker_id: str
    zone_id: str
    missing_ppe: str
    compliance_score: float
    severity: str
    image_path: Optional[str]
    is_resolved: bool
    resolved_by: Optional[str]
    resolution_notes: Optional[str]
    timestamp: datetime

    class Config:
        from_attributes = True
        
class ViolationSummaryCard(BaseModel):
    today_violations_count: int
    critical_violations_count: int
    resolved_violations_count: int
    active_cameras_count: int
    compliance_percentage: float
