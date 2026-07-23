from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.app.database.database import Base

class Detection(Base):
    __tablename__ = "detections"
    
    id = Column(Integer, primary_key=True, index=True)
    camera_id = Column(String(50), ForeignKey("cameras.id", ondelete="CASCADE"), nullable=False)
    worker_id = Column(String(50), nullable=False, index=True)  # Worker Track ID (e.g. "Worker_1")
    bbox = Column(String(100), nullable=False)                  # "[x1, y1, x2, y2]" coordinates
    status = Column(String(20), nullable=False)                 # SAFE, WARNING, VIOLATION, CRITICAL
    equipped_ppe = Column(Text, nullable=False, default="[]")    # JSON list of detected items
    missing_ppe = Column(Text, nullable=False, default="[]")     # JSON list of missing required items
    confidence = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    camera = relationship("Camera", back_populates="detections")
    violations = relationship("Violation", back_populates="detection", cascade="all, delete-orphan")
