from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.app.database.database import Base

class Camera(Base):
    __tablename__ = "cameras"
    
    id = Column(String(50), primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    rtsp_url = Column(String(255), nullable=False)
    location = Column(String(150), nullable=True)
    zone_id = Column(String(50), ForeignKey("zones.id", ondelete="RESTRICT"), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    zone = relationship("Zone")
    detections = relationship("Detection", back_populates="camera", cascade="all, delete-orphan")
    violations = relationship("Violation", back_populates="camera", cascade="all, delete-orphan")
