from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.app.database.database import Base

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    violation_id = Column(Integer, ForeignKey("violations.id", ondelete="CASCADE"), nullable=False)
    channels_sent = Column(String(100), nullable=False)       # comma-separated e.g. "email,sms,slack"
    message = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="SENT")  # SENT, DELIVERED, FAILED
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    violation = relationship("Violation", back_populates="alerts")
