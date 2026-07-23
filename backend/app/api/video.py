import os
import cv2
import shutil
import uuid
import logging
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlalchemy.orm import Session
from typing import Any

from backend.app.database.database import get_db
from backend.app.services.detection_service import DetectionService
from backend.app.api.auth import get_current_user
from backend.app.schemas.auth_schemas import UserOut

logger = logging.getLogger("ppe_detection.video_router")
router = APIRouter()

@router.post("/process")
async def process_uploaded_video(
    file: UploadFile = File(...),
    camera_id: str = Form("video_upload"),
    zone_id: str = Form("Zone_A"),
    db: Session = Depends(get_db),
    current_user: UserOut = Depends(get_current_user)
) -> Any:
    """
    Accepts video file uploads, processes frames sequentially, logs violations,
    and returns an aggregated compliance metric summary of the video.
    """
    logger.info(f"User {current_user.username} uploaded video: {file.filename} for analytics.")
    
    # Verify file format
    if not file.filename.lower().endswith((".mp4", ".avi", ".mov", ".mkv")):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File type not supported. Supported extensions: .mp4, .avi, .mov, .mkv"
        )
        
    temp_dir = "data/temp"
    os.makedirs(temp_dir, exist_ok=True)
    temp_filepath = os.path.join(temp_dir, f"{uuid.uuid4()}_{file.filename}")
    
    # Save the file temporarily
    try:
        with open(temp_filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        logger.error(f"Failed to write uploaded video file to disk: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not buffer video file."
        )

    # Process frame sequences
    cap = cv2.VideoCapture(temp_filepath)
    if not cap.isOpened():
        if os.path.exists(temp_filepath):
            os.remove(temp_filepath)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to open or decode video stream container."
        )

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    
    # Limit processing frame count for testing to prevent timeouts
    max_frames_to_process = 300
    frame_interval = max(1, int(fps / 2))  # Sample twice per second (approx every 15 frames)
    
    violation_frames_count = 0
    sampled_frames_count = 0
    unique_workers = set()
    aggregated_scores = []
    
    detection_service = DetectionService(db)
    
    try:
        frame_idx = 0
        while cap.isOpened() and sampled_frames_count < max_frames_to_process:
            ret, frame = cap.read()
            if not ret:
                break
                
            if frame_idx % frame_interval == 0:
                # Run standard detection logic
                results = detection_service.process_camera_frame(
                    frame=frame,
                    camera_id=camera_id,
                    zone_id=zone_id
                )
                
                compliance = results["compliance"]
                aggregated_scores.append(compliance["compliance_score"])
                sampled_frames_count += 1
                
                if compliance["status"] in ["WARNING", "VIOLATION", "CRITICAL"]:
                    violation_frames_count += 1
                    
                # Track unique workers seen
                for w in compliance["workers"]:
                    unique_workers.add(w["worker_id"])
                    
            frame_idx += 1
    except Exception as process_err:
        logger.error(f"Error during video parsing frame execution: {process_err}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Inference failure during execution: {process_err}"
        )
    finally:
        cap.release()
        if os.path.exists(temp_filepath):
            os.remove(temp_filepath)

    avg_compliance = sum(aggregated_scores) / len(aggregated_scores) if aggregated_scores else 100.0

    return {
        "filename": file.filename,
        "total_video_frames": total_frames,
        "sampled_frames_processed": sampled_frames_count,
        "violation_frames_count": violation_frames_count,
        "unique_workers_monitored": len(unique_workers),
        "avg_compliance_percentage": round(avg_compliance, 1),
        "status": "VIOLATION" if violation_frames_count > 0 else "SAFE"
    }
