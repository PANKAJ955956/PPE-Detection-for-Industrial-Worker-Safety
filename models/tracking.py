import cv2
import argparse
import logging
from ultralytics import YOLO
from backend.services.tracking_service import TrackingService

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("ppe_detection.tracking_test")

def run_tracking_pipeline(
    model_path: str,
    source: str,
    output_path: str,
    conf_threshold: float
) -> None:
    """
    Runs YOLOv11 person detection paired with centroid tracking.
    Renders persistent ID tags for each worker in real time.
    """
    logger.info(f"Loading model: {model_path}")
    model = YOLO(model_path)
    
    tracker = TrackingService()
    
    # Check if input is camera index or file
    try:
        source_val = int(source)
    except ValueError:
        source_val = source
        
    cap = cv2.VideoCapture(source_val)
    if not cap.isOpened():
        logger.error(f"Failed to open source feed: {source}")
        return
        
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    
    writer = None
    if output_path:
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        logger.info(f"Saving tracking output to: {output_path}")

    frame_idx = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        results = model(frame, conf=conf_threshold, verbose=False)
        detections = results[0]
        
        # Filter for person classes (usually 0 in YOLO COCO and 0 in our PPE model)
        person_bboxes = []
        if detections.boxes is not None:
            for box in detections.boxes:
                cls_id = int(box.cls[0])
                if cls_id == 0:  # Person class index
                    person_bboxes.append(box.xyxy[0].tolist())
                    
        # Update tracking service
        tracked_workers = tracker.track_workers(person_bboxes)
        
        # Render tracked worker bounding boxes
        for worker in tracked_workers:
            bbox = [int(v) for v in worker["bbox"]]
            w_id = worker["track_id"]
            
            # Draw tracking box and label
            cv2.rectangle(frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (255, 0, 0), 2)
            cv2.putText(
                frame,
                w_id,
                (bbox[0], max(15, bbox[1] - 5)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 0, 0),
                2
            )
            
        if writer:
            writer.write(frame)
            
        frame_idx += 1
        if frame_idx % 100 == 0:
            logger.info(f"Processed {frame_idx} frames...")
            
    cap.release()
    if writer:
        writer.release()
    logger.info("Tracking pipeline validation finished.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Multi-Worker Bounding Box Tracking Validation CLI")
    parser.add_argument("--model", type=str, default="yolo11n.pt", help="Path to YOLOv11 model weights")
    parser.add_argument("--source", type=str, required=True, help="Input video path or camera index (e.g. 0)")
    parser.add_argument("--out", type=str, default="", help="Path to save annotated output video file")
    parser.add_argument("--conf", type=float, default=0.45, help="Confidence threshold")
    
    args = parser.parse_args()
    
    run_tracking_pipeline(
        model_path=args.model,
        source=args.source,
        output_path=args.out,
        conf_threshold=args.conf
    )
