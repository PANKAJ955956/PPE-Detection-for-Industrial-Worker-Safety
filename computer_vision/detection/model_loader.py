import os
import logging
import threading
from typing import Tuple, Optional
from ultralytics import YOLO
from backend.app.config.config import settings

logger = logging.getLogger("ppe_detection.model_loader")

class ModelLoader:
    """
    Singleton Loader to cache YOLOv11 weights.
    Prevents re-initializing expensive model parameters during UI updates.
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(ModelLoader, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized:
            return
            
        self.model_path = os.path.join("weights", "ppe_best.pt")
        self.person_model_path = settings.YOLO_MODEL_PATH  # Default yolo11n.pt
        self.model = None
        self.ppe_configured = False
        
        self.load_lock = threading.Lock()
        self._load_cached_models()
        self._initialized = True

    def _load_cached_models(self) -> None:
        """Loads available YOLO models into RAM caches."""
        with self.load_lock:
            try:
                # 1. Look for fine-tuned PPE weights
                if os.path.exists(self.model_path):
                    logger.info(f"Loading custom fine-tuned PPE YOLO model: {self.model_path}")
                    self.model = YOLO(self.model_path)
                    self.ppe_configured = True
                else:
                    # 2. Fallback to standard Person YOLO COCO model
                    logger.warning(f"Trained PPE model not found at {self.model_path}. Loading default Person YOLO model...")
                    self.model = YOLO(self.person_model_path)
                    self.ppe_configured = False
                
                # Move to inference device
                self.model.to(settings.INFERENCE_DEVICE)
            except Exception as e:
                logger.error(f"Error loading YOLO weights: {e}")
                # Raise error if no models can be loaded
                raise RuntimeError(f"YOLO Model Loading Failed: {e}")

    def get_model(self) -> Tuple[YOLO, bool]:
        """
        Returns (YOLO_instance, ppe_configured_flag).
        """
        return self.model, self.ppe_configured
