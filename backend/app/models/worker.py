from sqlalchemy import Column, String, Boolean, DateTime
from datetime import datetime
from backend.app.database.database import Base

class Worker(Base):
    __tablename__ = "workers"
    
    id = Column(String(50), primary_key=True, index=True)  # Employee ID or Tracker UUID
    name = Column(String(100), nullable=True)
    department = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True)
    last_seen_camera = Column(String(50), nullable=True)
    last_seen_time = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
