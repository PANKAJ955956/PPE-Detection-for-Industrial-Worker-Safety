from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class SystemSettingsUpdate(BaseModel):
    value: str = Field(..., description="String value representation of the configuration key")
    description: Optional[str] = None

class SystemSettingsOut(BaseModel):
    key: str
    value: str
    description: Optional[str]
    updated_at: datetime

    class Config:
        from_attributes = True
        
class SystemSettingsBatch(BaseModel):
    settings: dict = Field(..., description="Key-value mapping to update in batch")
    description: Optional[str] = None
