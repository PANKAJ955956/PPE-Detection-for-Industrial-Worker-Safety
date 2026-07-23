from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from backend.app.database.database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(50), nullable=False)               # User ID or username
    action = Column(String(100), nullable=False)               # e.g., "USER_LOGIN", "UPDATE_ZONE_RULES", "RESOLVE_VIOLATION"
    details = Column(Text, nullable=True)                      # JSON/Text details of the operation
    ip_address = Column(String(45), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
