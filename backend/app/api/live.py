import cv2
import json
import asyncio
import logging
import base64
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from typing import Optional

from backend.app.database.database import get_db
from backend.app.services.detection_service import DetectionService
from backend.app.services.camera_service import CameraService

logger = logging.getLogger("ppe_detection.live_websocket")
router = APIRouter()

class ConnectionManager:
    """
    Tracks and distributes active WebSocket listener threads.
    """
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        await websocket.send_json(message)

manager = ConnectionManager()

@router.websocket("/stream/{camera_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    camera_id: str,
    db: Session = Depends(get_db)
):
    """
    Exposes real-time WebSocket connection to ingest video stream frame-by-frame,
    run YOLOv11 + Compliance check, draw overlays, and send base64 frames back to the client.
    """
    await manager.connect(websocket)
    logger.info(f"WebSocket client connected to stream camera: {camera_id}")
    
    # Initialize services
    camera_service = CameraService(db)
    detection_service = DetectionService(db)
    
    # Resolve RTSP or file source configuration
    rtsp_url = 0  # Default to local webcam
    zone_id = "Zone_A"
    
    try:
        camera = camera_service.get_camera_by_id(camera_id)
        zone_id = camera.zone_id
        if camera.rtsp_url.lower() != "webcam" and not camera.rtsp_url.startswith("rtsp://mock"):
            rtsp_url = camera.rtsp_url
    except Exception:
        logger.warning(f"Could not find configuration for camera '{camera_id}'. Defaulting to Webcam / Mock loop.")
        # Create a mock database camera if missing to avoid breaking
        try:
            from backend.app.models.camera import Camera
            from backend.app.models.zone import Zone
            # Verify Zone_A exists
            if not db.query(Zone).filter(Zone.id == "Zone_A").first():
                db.add(Zone(id="Zone_A", name="Default Zone", mandatory_ppe='["helmet", "vest"]'))
                db.commit()
            if not db.query(Camera).filter(Camera.id == camera_id).first():
                db.add(Camera(id=camera_id, name="Assembly Camera", rtsp_url="rtsp://mock-1", zone_id="Zone_A"))
                db.commit()
        except Exception:
            pass

    cap = cv2.VideoCapture(rtsp_url)
    
    # If standard feed fails to open, initialize mock feed loop (using synthetic generators)
    is_mock = False
    if not cap.isOpened():
        logger.warning(f"Failed to open source feed '{rtsp_url}'. Starting mock visual feed generation.")
        is_mock = True

    try:
        frame_count = 0
        while True:
            # 1. Obtain image frame
            if is_mock:
                # Generate a black frame with mock worker shapes
                frame = np_generate_mock_frame(frame_count)
                await asyncio.sleep(0.1)  # Limit to 10 FPS
            else:
                ret, frame = cap.read()
                if not ret:
                    # If file stream reaches EOF, restart it
                    if isinstance(rtsp_url, str) and os.path.exists(rtsp_url):
                        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                        continue
                    logger.warning("RTSP stream read returned False. Re-attempting connection...")
                    await asyncio.sleep(1.0)
                    cap = cv2.VideoCapture(rtsp_url)
                    continue
                
                # Sample frame rates to prevent WebSocket network saturation
                # Ingest every 3rd frame (roughly 10 FPS on standard feeds)
                frame_count += 1
                if frame_count % 3 != 0:
                    continue

            # 2. Run safety CV processing
            results = detection_service.process_camera_frame(
                frame=frame,
                camera_id=camera_id,
                zone_id=zone_id
            )
            
            # 3. Base64 encode annotated visual frame
            annotated_frame = results["annotated_frame"]
            ret_encode, buffer = cv2.imencode(".jpg", annotated_frame)
            if not ret_encode:
                continue
                
            frame_base64 = base64.b64encode(buffer).decode("utf-8")
            
            # 4. Dispatch WebSocket JSON payload
            payload = {
                "camera_id": camera_id,
                "compliance": results["compliance"],
                "frame": f"data:image/jpeg;base64,{frame_base64}"
            }
            
            await manager.send_personal_message(payload, websocket)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info(f"WebSocket client disconnected from stream camera: {camera_id}")
    except Exception as e:
        logger.error(f"WebSocket stream execution error: {e}")
        try:
            manager.disconnect(websocket)
        except Exception:
            pass
    finally:
        cap.release()

def np_generate_mock_frame(tick: int) -> any:
    """
    Generates a synthetic frame using numpy drawings to simulate camera footage.
    """
    import numpy as np
    # 640x480 dark floor
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Draw floor lines
    cv2.line(img, (50, 400), (590, 400), (80, 80, 80), 2)
    
    # Calculate walk path using sine loop
    offset_x = int(math_sine_movement(tick))
    
    # Draw worker grey torso box
    cv2.rectangle(img, (200 + offset_x, 150), (320 + offset_x, 380), (120, 120, 120), -1)
    
    # Draw vest (orange rect)
    cv2.rectangle(img, (220 + offset_x, 200), (300 + offset_x, 320), (0, 165, 255), -1)
    
    # Draw helmet (blue circle on top)
    cv2.circle(img, (260 + offset_x, 130), 20, (255, 0, 0), -1)
    
    return img

def math_sine_movement(tick: int) -> float:
    import math
    return math.sin(tick * 0.05) * 120.0
