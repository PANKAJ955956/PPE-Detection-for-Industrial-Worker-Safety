from pydantic import BaseModel
from datetime import datetime

class AlertOut(BaseModel):
    id: int
    violation_id: int
    channels_sent: str
    message: str
    status: str
    timestamp: datetime

    class Config:
        from_attributes = True
