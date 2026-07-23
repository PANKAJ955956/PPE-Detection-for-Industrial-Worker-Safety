from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.app.database.database import Base

class Violation(Base):
    __tablename__ = "violations"
    
    id = Column(Integer, primary_key=True, index=True)
    camera_id = Column(String(50), ForeignKey("cameras.id", ondelete="CASCADE"), nullable=False)
    detection_id = Column(Integer, ForeignKey("detections.id", ondelete="SET NULL"), nullable=True)
    worker_id = Column(String(50), nullable=False, index=True)
    zone_id = Column(String(50), nullable=False)
    missing_ppe = Column(Text, nullable=False)                 # JSON list e.g., '["helmet", "vest"]'
    compliance_score = Column(Float, nullable=False)            # The site compliance score at this moment
    severity = Column(String(20), nullable=False)               # WARNING, VIOLATION, CRITICAL
    image_path = Column(String(255), nullable=True)             # Relative URL to stored violation image frame
    is_resolved = Column(Boolean, default=False)
    resolved_by = Column(String(50), nullable=True)
    resolution_notes = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    camera = relationship("Camera", back_populates="violations")
    detection = relationship("Detection", back_populates="violations")
    alerts = relationship("Alert", back_populates="violation", cascade="all, delete-orphan")
