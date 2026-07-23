from backend.app.schemas.auth_schemas import UserRegister, UserLogin, UserOut, Token, TokenRefresh, TokenData
from backend.app.schemas.camera_schemas import CameraCreate, CameraUpdate, CameraOut
from backend.app.schemas.zone_schemas import ZoneCreate, ZoneUpdate, ZoneOut
from backend.app.schemas.worker_schemas import WorkerCreate, WorkerUpdate, WorkerOut
from backend.app.schemas.detection_schemas import DetectionOut
from backend.app.schemas.violation_schemas import ViolationResolve, ViolationOut, ViolationSummaryCard
from backend.app.schemas.alert_schemas import AlertOut
from backend.app.schemas.report_schemas import ReportRequest, ReportOut, StatisticsOut
from backend.app.schemas.system_settings_schemas import SystemSettingsUpdate, SystemSettingsOut, SystemSettingsBatch

__all__ = [
    "UserRegister",
    "UserLogin",
    "UserOut",
    "Token",
    "TokenRefresh",
    "TokenData",
    "CameraCreate",
    "CameraUpdate",
    "CameraOut",
    "ZoneCreate",
    "ZoneUpdate",
    "ZoneOut",
    "WorkerCreate",
    "WorkerUpdate",
    "WorkerOut",
    "DetectionOut",
    "ViolationResolve",
    "ViolationOut",
    "ViolationSummaryCard",
    "AlertOut",
    "ReportRequest",
    "ReportOut",
    "StatisticsOut",
    "SystemSettingsUpdate",
    "SystemSettingsOut",
    "SystemSettingsBatch"
]
