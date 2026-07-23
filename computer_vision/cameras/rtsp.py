import time
import logging
import cv2
import threading
from computer_vision.cameras.base_camera import BaseCameraSource

logger = logging.getLogger("ppe_detection.rtsp")

class RTSPCameraSource(BaseCameraSource):
    """
    Handles connection to RTSP/IP CCTV camera feeds.
    Includes an automatic reconnection daemon thread loop.
    """
    def __init__(self, camera_id: str, camera_name: str, source: str, zone_id: str):
        super().__init__(camera_id, camera_name, source, zone_id)
        self.reconnect_delay = 5.0  # seconds between reconnect attempts
        
    def connect(self) -> bool:
        with self.lock:
            if self.connected:
                return True
                
            logger.info(f"Connecting to RTSP feed [{self.source}] for Camera [{self.camera_id}]...")
            
            # Use OpenCV to open RTSP stream
            self.cap = cv2.VideoCapture(self.source)
            if not self.cap.isOpened():
                logger.error(f"Failed to open RTSP stream for Camera [{self.camera_id}].")
                self.cap = None
                self.connected = False
                return False
                
            self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 640
            self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 480
            self.connected = True
            logger.info(f"RTSP stream connected successfully for Camera [{self.camera_id}].")
            return True

    def _capture_loop(self) -> None:
        """Overridden capture loop containing automatic reconnection logic."""
        frame_count = 0
        start_time = time.time()
        
        while self.running:
            # Reconnection logic
            if not self.is_connected():
                logger.info(f"Camera [{self.camera_id}] connection lost. Reconnecting in {self.reconnect_delay} seconds...")
                self.reconnecting = True
                
                # Release previous capture object
                with self.lock:
                    if self.cap:
                        self.cap.release()
                        self.cap = None
                        
                time.sleep(self.reconnect_delay)
                if not self.running:
                    break
                    
                success = self.connect()
                if not success:
                    continue
                else:
                    self.reconnecting = False
                    start_time = time.time()
                    frame_count = 0
            
            ret, frame = self.cap.read()
            if not ret:
                logger.warning(f"Failed to read frame from RTSP stream for Camera [{self.camera_id}]. Marking offline.")
                with self.lock:
                    self.connected = False
                continue
                
            self.last_frame_time = time.time()
            frame_count += 1
            
            # FPS Tracking
            elapsed = time.time() - start_time
            if elapsed >= 1.0:
                self.fps = frame_count / elapsed
                frame_count = 0
                start_time = time.time()
                
            # Buffer queue frame
            if self.frame_queue.full():
                try:
                    self.frame_queue.get_nowait()
                except Exception:
                    pass
            try:
                self.frame_queue.put_nowait(frame)
            except Exception as e:
                logger.error(f"Buffer write error in RTSP Camera [{self.camera_id}]: {e}")
                
        # Cleanup
        with self.lock:
            if self.cap:
                self.cap.release()
                self.cap = None
            self.connected = False
