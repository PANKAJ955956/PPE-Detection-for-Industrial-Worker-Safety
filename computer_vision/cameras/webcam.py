import logging
import cv2
from typing import Union
from computer_vision.cameras.base_camera import BaseCameraSource

logger = logging.getLogger("ppe_detection.webcam")

class LocalWebcamSource(BaseCameraSource):
    """
    Handles local integrated or USB webcam sources using DirectShow and default camera devices.
    """
    def __init__(self, camera_id: str, camera_name: str, source: Union[int, str], zone_id: str):
        super().__init__(camera_id, camera_name, str(source), zone_id)
        
    def connect(self) -> bool:
        with self.lock:
            if self.connected:
                return True
                
            try:
                device_idx = int(self.source)
            except ValueError:
                logger.error(f"Invalid local camera device index for Camera [{self.camera_id}]: {self.source}")
                return False
                
            logger.info(f"Connecting to Local Webcam [Index {device_idx}] via DirectShow...")
            # Try DirectShow first on Windows
            self.cap = cv2.VideoCapture(device_idx, cv2.CAP_DSHOW)
            
            if not self.cap.isOpened():
                logger.warning(f"DirectShow connection failed for device index {device_idx}. Falling back to default driver...")
                self.cap = cv2.VideoCapture(device_idx)
                
            if not self.cap.isOpened():
                logger.error(f"Unable to access Local Webcam on index {device_idx}.")
                self.cap = None
                self.connected = False
                return False
                
            # Configure frame buffer metrics
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 640
            self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 480
            self.connected = True
            logger.info(f"Local Webcam connected. Resolution: {self.width}x{self.height}")
            return True
