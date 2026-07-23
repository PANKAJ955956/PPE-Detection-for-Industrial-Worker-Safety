import time
import logging
import threading
import queue
from typing import Optional, Tuple
import cv2
import numpy as np

logger = logging.getLogger("ppe_detection.base_camera")

class BaseCameraSource:
    """
    Abstract Base class for all camera source types.
    Runs a background thread to capture frames continuously in a thread-safe queue.
    Automatically drops stale frames to guarantee real-time latency.
    """
    def __init__(self, camera_id: str, camera_name: str, source: str, zone_id: str):
        self.camera_id = camera_id
        self.camera_name = camera_name
        self.source = source
        self.zone_id = zone_id
        
        self.cap = None
        self.thread = None
        self.running = False
        self.connected = False
        
        # Frame buffering
        self.frame_queue = queue.Queue(maxsize=3)
        self.last_frame = None
        
        # Telemetry
        self.fps = 0.0
        self.width = 640
        self.height = 480
        self.last_frame_time = 0.0
        self.reconnecting = False
        
        # Thread sync
        self.lock = threading.Lock()

    def connect(self) -> bool:
        """Establishes connection to the camera source."""
        raise NotImplementedError("Subclasses must implement connect()")

    def disconnect(self) -> None:
        """Terminates connection and clean resources."""
        self.stop()
        with self.lock:
            if self.cap:
                self.cap.release()
                self.cap = None
            self.connected = False
            self.reconnecting = False
        logger.info(f"Camera [{self.camera_id}] disconnected.")

    def start(self) -> None:
        """Starts background capture thread."""
        if self.running:
            return
            
        self.running = True
        self.thread = threading.Thread(target=self._capture_loop, name=f"cam-{self.camera_id}", daemon=True)
        self.thread.start()
        logger.info(f"Background capture thread started for Camera [{self.camera_id}].")

    def stop(self) -> None:
        """Stops background capture thread."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=1.0)
            self.thread = None

    def _capture_loop(self) -> None:
        """Background thread execution to fetch frames from device."""
        frame_count = 0
        start_time = time.time()
        
        while self.running:
            if not self.connected or self.cap is None:
                time.sleep(0.1)
                continue
                
            ret, frame = self.cap.read()
            if not ret:
                logger.warning(f"Failed to read frame from Camera [{self.camera_id}].")
                with self.lock:
                    self.connected = False
                continue
                
            self.last_frame_time = time.time()
            frame_count += 1
            
            # Calculate actual FPS
            elapsed = time.time() - start_time
            if elapsed >= 1.0:
                self.fps = frame_count / elapsed
                frame_count = 0
                start_time = time.time()
                
            # Thread-safe queue update: drop oldest frame if queue full
            try:
                if self.frame_queue.full():
                    try:
                        self.frame_queue.get_nowait()
                    except queue.Empty:
                        pass
                self.frame_queue.put_nowait(frame)
            except Exception as e:
                logger.error(f"Frame buffering error on Camera [{self.camera_id}]: {e}")

    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Reads the latest frame from queue.
        Returns (success, frame).
        """
        try:
            frame = self.frame_queue.get_nowait()
            self.last_frame = frame
            return True, frame
        except queue.Empty:
            if self.last_frame is not None:
                return True, self.last_frame
            return False, None

    def is_connected(self) -> bool:
        with self.lock:
            return self.connected
