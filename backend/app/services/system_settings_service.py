from typing import Dict, List, Optional
from sqlalchemy.orm import Session

from backend.app.models.system_settings import SystemSettings
from backend.app.repositories.system_settings_repository import SystemSettingsRepository

class SystemSettingsService:
    """
    Manages global variable configurations and updates the environment/db layers.
    """
    def __init__(self, db: Session):
        self.db = db
        self.settings_repo = SystemSettingsRepository(db)

    def get_setting(self, key: str) -> Optional[SystemSettings]:
        """
        Retrieves setting row by key string.
        """
        return self.settings_repo.get(key)

    def get_all_settings(self) -> List[SystemSettings]:
        """
        Retrieves all setting records.
        """
        return self.settings_repo.get_all()

    def update_setting(self, key: str, value: str, description: Optional[str] = None) -> SystemSettings:
        """
        Updates setting value dynamically, and reloads setting caches if active.
        """
        setting = self.settings_repo.set_value(key, value, description)
        
        # Optionally map changes back to settings model configs
        # For example, if SMTP username is updated, update setting configs dynamically.
        # This keeps the system highly dynamic!
        from backend.app.config.config import settings
        if hasattr(settings, key):
            # Try to convert to the correct type based on default
            default_val = getattr(settings, key)
            try:
                if isinstance(default_val, int):
                    setattr(settings, key, int(value))
                elif isinstance(default_val, float):
                    setattr(settings, key, float(value))
                elif isinstance(default_val, bool):
                    setattr(settings, key, value.lower() in ("true", "1", "yes"))
                else:
                    setattr(settings, key, value)
            except Exception:
                setattr(settings, key, value)
                
        return setting

    def get_setting_value(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """
        Convenience helper to read value of a specific setting key.
        """
        setting = self.get_setting(key)
        return setting.value if setting else default
