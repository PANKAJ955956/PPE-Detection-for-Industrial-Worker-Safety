# Import the SQLAlchemy Base class
from backend.app.database.database import Base

# Import all models to ensure they are registered on the metadata
from backend.app.models.user import User
from backend.app.models.zone import Zone
from backend.app.models.camera import Camera
from backend.app.models.worker import Worker
from backend.app.models.detection import Detection
from backend.app.models.violation import Violation
from backend.app.models.alert import Alert
from backend.app.models.report import Report
from backend.app.models.audit_log import AuditLog
from backend.app.models.system_settings import SystemSettings
