from pydantic import BaseModel
from datetime import datetime

class DetectionOut(BaseModel):
    id: int
    camera_id: str
    worker_id: str
    bbox: str
    status: str
    equipped_ppe: str
    missing_ppe: str
    confidence: float
    timestamp: datetime

    class Config:
        from_attributes = True
