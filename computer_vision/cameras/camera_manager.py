import logging
import cv2
from typing import Dict, List, Optional
from computer_vision.cameras.base_camera import BaseCameraSource
from computer_vision.cameras.webcam import LocalWebcamSource
from computer_vision.cameras.rtsp import RTSPCameraSource
from computer_vision.cameras.video_file import VideoFileSource

logger = logging.getLogger("ppe_detection.camera_manager")

class CameraManager:
    """
    Manages exactly 4 camera slots.
    Coordinates local webcam device scans, source connections, thread lifecycles, and slot telemetry.
    """
    def __init__(self):
        # 4 configurable slots: index 0 to 3
        self.slots: Dict[int, Optional[BaseCameraSource]] = {
            1: None,
            2: None,
            3: None,
            4: None
        }

    @staticmethod
    def scan_local_cameras() -> List[int]:
        """
        Scans local system indices 0-3 using DirectShow and default drivers to discover cameras.
        Returns a list of online webcam indices.
        """
        available_indices = []
        logger.info("Scanning for local camera hardware indexes 0-3...")
        for idx in range(4):
            # Attempt to open with DirectShow (fastest discovery on Windows)
            cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
            if not cap.isOpened():
                # Fallback to default
                cap = cv2.VideoCapture(idx)
                
            if cap.isOpened():
                available_indices.append(idx)
                cap.release()
                logger.info(f"Discovered active local camera at index: {idx}")
        return available_indices

    def setup_camera(
        self,
        slot_idx: int,
        camera_id: str,
        camera_name: str,
        source_type: str,
        source: str,
        zone_id: str
    ) -> bool:
        """
        Registers and initializes a camera source into the specified slot (1-4).
        Automatically releases any existing stream occupying the slot first.
        """
        if slot_idx not in self.slots:
            logger.error(f"Invalid camera slot registration index: {slot_idx}")
            return False
            
        # Clean up existing slot
        self.release_slot(slot_idx)
        
        logger.info(f"Setting up slot {slot_idx} with Camera ID: {camera_id}, Type: {source_type}")
        
        cam_source = None
        if source_type in ["LOCAL_CAMERA", "USB_CAMERA"]:
            cam_source = LocalWebcamSource(camera_id, camera_name, source, zone_id)
        elif source_type in ["RTSP", "HTTP_STREAM"]:
            cam_source = RTSPCameraSource(camera_id, camera_name, source, zone_id)
        elif source_type == "VIDEO_FILE":
            cam_source = VideoFileSource(camera_id, camera_name, source, zone_id)
        else:
            logger.error(f"Unsupported camera source type: {source_type}")
            return False
            
        # Connect & start background capture
        connected = cam_source.connect()
        if connected:
            cam_source.start()
            self.slots[slot_idx] = cam_source
            logger.info(f"Slot {slot_idx} successfully connected and started.")
            return True
        else:
            logger.warning(f"Failed to connect camera source for Slot {slot_idx}.")
            # Store offline source so UI can see offline status and retry
            self.slots[slot_idx] = cam_source
            return False

    def release_slot(self, slot_idx: int) -> None:
        """Disconnects and releases the stream in the specified slot."""
        cam = self.slots.get(slot_idx)
        if cam:
            logger.info(f"Releasing slot {slot_idx}...")
            cam.disconnect()
            self.slots[slot_idx] = None

    def get_camera(self, slot_idx: int) -> Optional[BaseCameraSource]:
        """Retrieves the camera source in the specified slot."""
        return self.slots.get(slot_idx)

    def get_active_streams_count(self) -> int:
        """Returns the count of currently connected (online) camera streams."""
        count = 0
        for cam in self.slots.values():
            if cam and cam.is_connected():
                count += 1
        return count

    def disconnect_all(self) -> None:
        """Stops and releases all camera stream slots."""
        logger.info("Disconnecting all active camera manager slots...")
        for slot_idx in list(self.slots.keys()):
            self.release_slot(slot_idx)
