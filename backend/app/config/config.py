import os
from typing import Optional, List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    # App Settings
    PROJECT_NAME: str = "Enterprise PPE Detection Platform"
    PROJECT_VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    
    # Security Settings
    SECRET_KEY: str = Field(default="SUPER_SECRET_SECURITY_JWT_KEY_955956", description="JWT Signing Key")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 Hours
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS Settings
    ALLOWED_ORIGINS: List[str] = ["*"]
    
    # Database Settings
    # Supports SQLite local fallback and MySQL enterprise setup
    DATABASE_URL: str = Field(default="sqlite:///./ppe_safety.db", description="Database Connection URI")
    
    # Redis & Celery Cache / Queue Settings
    REDIS_URL: str = Field(default="redis://localhost:6379/0", description="Redis connection URL")
    CELERY_BROKER_URL: str = Field(default="redis://localhost:6379/0", description="Celery broker connection URL")
    CELERY_RESULT_BACKEND: str = Field(default="redis://localhost:6379/0", description="Celery result backend URL")
    
    # Computer Vision / YOLOv11 Settings
    YOLO_MODEL_PATH: str = Field(default="yolo11n.pt", description="Path to trained YOLOv11 weights (.pt or .onnx)")
    CONFIDENCE_THRESHOLD: float = 0.50
    NMS_IOU_THRESHOLD: float = 0.45
    INFERENCE_DEVICE: str = "cpu"  # "cpu" or "cuda" or "0"
    TRACKER_MAX_MISSED_FRAMES: int = 30
    
    # Notification & Alert Engine Credentials
    # Email SMTP Settings
    SMTP_SERVER: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SENDER_EMAIL: str = "safety-alerts@factory.com"
    SUPERVISOR_EMAIL: str = "safety-officer@factory.com"
    
    # Twilio SMS / WhatsApp Settings
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_PHONE_NUMBER: str = "+1234567890"
    SUPERVISOR_PHONE_NUMBER: str = "+1234567890"
    
    # WhatsApp Configs (Optional, uses Twilio WhatsApp channel)
    WHATSAPP_FROM_NUMBER: str = "whatsapp:+14155238886"
    SUPERVISOR_WHATSAPP_NUMBER: str = "whatsapp:+1234567890"
    
    # Third-Party Messaging Webhooks
    SLACK_WEBHOOK_URL: str = ""
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""
    
    # Environment config
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

settings = Settings()
