import os
import time
import logging
import cv2
from computer_vision.cameras.base_camera import BaseCameraSource

logger = logging.getLogger("ppe_detection.video_file")

class VideoFileSource(BaseCameraSource):
    """
    Handles local video file sources.
    Automatically loops the playback when the end of the video file is reached.
    """
    def __init__(self, camera_id: str, camera_name: str, source: str, zone_id: str):
        super().__init__(camera_id, camera_name, source, zone_id)
        
    def connect(self) -> bool:
        with self.lock:
            if self.connected:
                return True
                
            if not os.path.exists(self.source):
                logger.error(f"Video file source path does not exist for Camera [{self.camera_id}]: {self.source}")
                return False
                
            logger.info(f"Opening Video File [{self.source}] for Camera [{self.camera_id}]...")
            self.cap = cv2.VideoCapture(self.source)
            
            if not self.cap.isOpened():
                logger.error(f"Failed to open video file: {self.source}")
                self.cap = None
                self.connected = False
                return False
                
            self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 640
            self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 480
            self.connected = True
            logger.info(f"Video file stream loaded. Resolution: {self.width}x{self.height}")
            return True

    def _capture_loop(self) -> None:
        """Looping capture execution."""
        frame_count = 0
        start_time = time.time()
        
        while self.running:
            if not self.is_connected() or self.cap is None:
                time.sleep(0.1)
                continue
                
            ret, frame = self.cap.read()
            if not ret:
                # Loop back to frame 0
                logger.info(f"Reached end of video file for Camera [{self.camera_id}]. Looping back...")
                with self.lock:
                    if self.cap:
                        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                time.sleep(0.1)
                continue
                
            self.last_frame_time = time.time()
            frame_count += 1
            
            # FPS tracking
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
                logger.error(f"Buffer write error in Video File Camera [{self.camera_id}]: {e}")
                
            # Sleep slightly to match standard playback frame rates
            time.sleep(0.03)  # Approx ~30 FPS loop pacing
            
        with self.lock:
            if self.cap:
                self.cap.release()
                self.cap = None
            self.connected = False
