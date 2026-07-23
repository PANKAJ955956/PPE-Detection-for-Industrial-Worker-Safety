from sqlalchemy import Column, String, Text, DateTime
from datetime import datetime
from backend.app.database.database import Base

class Zone(Base):
    __tablename__ = "zones"
    
    id = Column(String(50), primary_key=True, index=True)  # e.g., "Zone_A", "Zone_B"
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    mandatory_ppe = Column(Text, nullable=False, default="[]")    # JSON array e.g. '["helmet", "vest"]'
    recommended_ppe = Column(Text, nullable=False, default="[]")  # JSON array e.g. '["gloves", "goggles"]'
    created_at = Column(DateTime, default=datetime.utcnow)
