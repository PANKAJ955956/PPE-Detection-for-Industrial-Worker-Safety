from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class ZoneCreate(BaseModel):
    id: str = Field(..., description="Unique zone identifier, e.g. Zone_A")
    name: str = Field(..., max_length=100)
    description: Optional[str] = None
    mandatory_ppe: List[str] = Field(default=[], description="List of mandatory PPE items")
    recommended_ppe: List[str] = Field(default=[], description="List of recommended PPE items")

class ZoneUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    mandatory_ppe: Optional[List[str]] = None
    recommended_ppe: Optional[List[str]] = None

class ZoneOut(BaseModel):
    id: str
    name: str
    description: Optional[str]
    mandatory_ppe: str  # JSON String stored in DB
    recommended_ppe: str  # JSON String stored in DB
    created_at: datetime

    class Config:
        from_attributes = True
