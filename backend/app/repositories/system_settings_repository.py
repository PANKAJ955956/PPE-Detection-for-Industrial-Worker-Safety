from typing import List, Optional
from sqlalchemy.orm import Session
from backend.app.models.system_settings import SystemSettings

class SystemSettingsRepository:
    """
    Dedicated settings repository for managing dynamic configurations.
    """
    def __init__(self, db: Session):
        self.db = db

    def get(self, key: str) -> Optional[SystemSettings]:
        """
        Retrieves setting row by key string.
        """
        return self.db.query(SystemSettings).filter(SystemSettings.key == key).first()

    def get_all(self) -> List[SystemSettings]:
        """
        Retrieves all setting records.
        """
        return self.db.query(SystemSettings).all()

    def set_value(self, key: str, value: str, description: Optional[str] = None) -> SystemSettings:
        """
        Inserts or updates key-value records.
        """
        setting = self.get(key)
        if not setting:
            setting = SystemSettings(key=key, value=value, description=description)
            self.db.add(setting)
        else:
            setting.value = value
            if description:
                setting.description = description
        self.db.commit()
        self.db.refresh(setting)
        return setting
