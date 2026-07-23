from backend.app.api.auth import router as auth_router
from backend.app.api.detect import router as detect_router
from backend.app.api.video import router as video_router
from backend.app.api.live import router as live_router
from backend.app.api.alerts import router as alerts_router
from backend.app.api.reports import router as reports_router
from backend.app.api.statistics import router as statistics_router
from backend.app.api.users import router as users_router
from backend.app.api.cameras import router as cameras_router
from backend.app.api.zones import router as zones_router
from backend.app.api.workers import router as workers_router
from backend.app.api.settings import router as settings_router

__all__ = [
    "auth_router",
    "detect_router",
    "video_router",
    "live_router",
    "alerts_router",
    "reports_router",
    "statistics_router",
    "users_router",
    "cameras_router",
    "zones_router",
    "workers_router",
    "settings_router",
]
