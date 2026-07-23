import cv2
import numpy as np
import logging
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlalchemy.orm import Session
from typing import Any, Optional

from backend.app.database.database import get_db
from backend.app.services.detection_service import DetectionService
from backend.app.api.auth import get_current_user
from backend.app.schemas.auth_schemas import UserOut

logger = logging.getLogger("ppe_detection.detect_router")
router = APIRouter()

@router.post("/image")
async def detect_uploaded_image(
    file: UploadFile = File(...),
    camera_id: str = Form("image_upload"),
    zone_id: str = Form("Zone_A"),
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(get_current_user)
) -> Any:
    """
    Accepts single image upload, performs YOLOv11 detection + safety engine compliance checks,
    logs results to DB, triggers active alerts, and returns structured analysis payload.
    """
    logger.info(f"User {current_user.username} uploaded image for detection on camera: {camera_id} (Zone: {zone_id})")
    
    # Read image file bytes
    try:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is not a valid image format."
            )
    except Exception as e:
        logger.error(f"Error decoding image file: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Decoding failure: {e}"
        )

    # Initialize detection service
    try:
        detection_service = DetectionService(db)
        results = detection_service.process_camera_frame(
            frame=img,
            camera_id=camera_id,
            zone_id=zone_id
        )
        
        # Strip annotated frame (which is a numpy array) before returning JSON response
        # To display it, the user can fetch the violation image path if it was saved.
        response_payload = {
            "compliance": results["compliance"],
            "image_url": results.get("image_path")
        }
        return response_payload
        
    except Exception as e:
        logger.error(f"Inference processing failure: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Detection processing failure: {e}"
        )
