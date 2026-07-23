from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class ReportRequest(BaseModel):
    report_type: str = Field(..., description="Daily, Weekly, Monthly")
    start_date: datetime
    end_date: datetime

class ReportOut(BaseModel):
    id: int
    title: str
    report_type: str
    start_date: datetime
    end_date: datetime
    total_detections: int
    total_violations: int
    avg_compliance_score: float
    filepath: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
        
class StatisticsOut(BaseModel):
    total_workers: int
    total_violations: int
    avg_compliance_score: float
    severity_distribution: dict
    top_unsafe_cameras: list
    missing_ppe_distribution: dict
    hourly_trend: list
