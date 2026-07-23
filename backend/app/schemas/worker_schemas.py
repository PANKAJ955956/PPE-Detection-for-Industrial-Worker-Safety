from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class WorkerCreate(BaseModel):
    id: str = Field(..., description="Unique track ID or registration card code")
    name: Optional[str] = None
    department: Optional[str] = None
    is_active: Optional[bool] = True

class WorkerUpdate(BaseModel):
    name: Optional[str] = None
    department: Optional[str] = None
    is_active: Optional[bool] = None

class WorkerOut(BaseModel):
    id: str
    name: Optional[str]
    department: Optional[str]
    is_active: bool
    last_seen_camera: Optional[str]
    last_seen_time: datetime
    created_at: datetime

    class Config:
        from_attributes = True
