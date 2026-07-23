import os
import logging
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST, Gauge

from backend.app.config.config import settings
from backend.app.database.database import engine, SessionLocal
from backend.app.database.base import Base
from backend.app.middleware.logging_middleware import LoggingMiddleware
from backend.app.middleware.prometheus_middleware import PrometheusMiddleware

# Import API routers
from backend.app.api import (
    auth_router,
    detect_router,
    video_router,
    live_router,
    alerts_router,
    reports_router,
    statistics_router,
    users_router,
    cameras_router,
    zones_router,
    workers_router,
    settings_router
)

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("ppe_detection.main")

# Create local directories
os.makedirs("data/uploads", exist_ok=True)
os.makedirs("data/reports", exist_ok=True)

# Build database schema tables
try:
    logger.info("Initializing database schema migrations...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database schemas compiled successfully.")
except Exception as e:
    logger.error(f"Failed to compile database schemas: {e}")

# Seed default safety zones and an admin user if tables are empty
db = SessionLocal()
try:
    from backend.app.models.zone import Zone
    from backend.app.models.user import User
    from backend.app.core.security import get_password_hash
    
    # 1. Seed Zones
    if db.query(Zone).count() == 0:
        logger.info("Seeding default safety zones Rule matrices...")
        default_zones = [
            Zone(
                id="Zone_A",
                name="Standard Factory Floor",
                description="Requires safety helmet and safety vest. High-visibility gloves recommended.",
                mandatory_ppe='["helmet", "vest"]',
                recommended_ppe='["gloves"]'
            ),
            Zone(
                id="Zone_B",
                name="Heavy Machinery Area",
                description="Mandatory helmet, vest, safety gloves, and goggles compliance.",
                mandatory_ppe='["helmet", "vest", "gloves", "goggles"]',
                recommended_ppe='["mask"]'
            ),
            Zone(
                id="Zone_C",
                name="Hazardous restricted zone",
                description="Full safety equipment requirement: Helmet, vest, gloves, goggles, and safety boots.",
                mandatory_ppe='["helmet", "vest", "gloves", "goggles", "boots"]',
                recommended_ppe='["mask", "face_shield"]'
            )
        ]
        db.add_all(default_zones)
        db.commit()

    # 2. Seed Admin user
    if db.query(User).count() == 0:
        logger.info("Seeding default supervisor account profile...")
        admin_user = User(
            username="admin",
            email="admin@factory-safety.com",
            password_hash=get_password_hash("admin123"),
            role="Admin"
        )
        db.add(admin_user)
        db.commit()
        
finally:
    db.close()

# Initialize FastAPI App
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description="Enterprise AI Safety Monitoring Backend API"
)

# CORS configurations
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom Middlewares (Logging & Metrics tracking)
app.add_middleware(LoggingMiddleware)
app.add_middleware(PrometheusMiddleware)

# Expose Prometheus scraping route
@app.get("/metrics")
def get_prometheus_metrics():
    """
    Exposes metrics for Prometheus scrapers.
    """
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

# Mount files storage folder for downloadable uploads/reports
app.mount("/static", StaticFiles(directory="data"), name="static")

# Mount API Routers
app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
app.include_router(detect_router, prefix="/api/detect", tags=["Image Detection"])
app.include_router(video_router, prefix="/api/video", tags=["Video Processing"])
app.include_router(live_router, prefix="/api/live", tags=["Real-time Live Stream"])
app.include_router(alerts_router, prefix="/api/alerts", tags=["Compliance Alerts"])
app.include_router(reports_router, prefix="/api/reports", tags=["Safety Reports"])
app.include_router(statistics_router, prefix="/api/statistics", tags=["Dashboard Statistics"])
app.include_router(users_router, prefix="/api/users", tags=["Users Management"])
app.include_router(cameras_router, prefix="/api/cameras", tags=["CCTV Cameras Config"])
app.include_router(zones_router, prefix="/api/zones", tags=["Safety Zones Config"])
app.include_router(workers_router, prefix="/api/workers", tags=["Workers Roster"])
app.include_router(settings_router, prefix="/api/settings", tags=["System Settings"])

@app.get("/")
def read_root():
    """
    Root status check.
    """
    return {
        "status": "online",
        "app": settings.PROJECT_NAME,
        "version": settings.PROJECT_VERSION
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
