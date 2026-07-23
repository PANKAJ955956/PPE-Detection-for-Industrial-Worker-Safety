from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class CameraCreate(BaseModel):
    id: str = Field(..., description="Unique ID for the camera stream, e.g. cam_01")
    name: str = Field(..., max_length=100)
    rtsp_url: str = Field(..., description="RTSP streaming URL or file source")
    location: Optional[str] = None
    zone_id: str
    is_active: Optional[bool] = True

class CameraUpdate(BaseModel):
    name: Optional[str] = None
    rtsp_url: Optional[str] = None
    location: Optional[str] = None
    zone_id: Optional[str] = None
    is_active: Optional[bool] = None

class CameraOut(BaseModel):
    id: str
    name: str
    rtsp_url: str
    location: Optional[str]
    zone_id: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
