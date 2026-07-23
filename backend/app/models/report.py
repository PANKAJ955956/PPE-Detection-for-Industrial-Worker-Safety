from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from backend.app.database.database import Base

class Report(Base):
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    report_type = Column(String(50), nullable=False)          # Daily, Weekly, Monthly
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    total_detections = Column(Integer, nullable=False, default=0)
    total_violations = Column(Integer, nullable=False, default=0)
    avg_compliance_score = Column(Float, nullable=False, default=100.0)
    filepath = Column(String(255), nullable=True)             # Path to download PDF/Excel file
    created_at = Column(DateTime, default=datetime.utcnow)
