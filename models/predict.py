import os
import cv2
import argparse
import logging
from ultralytics import YOLO

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("ppe_detection.predict")

def run_prediction(
    model_path: str,
    source_path: str,
    output_dir: str,
    conf_threshold: float
) -> None:
    """
    Runs YOLOv11 inference on a single image or video file.
    Draws annotated bounding boxes and saves outputs to the destination directory.
    """
    logger.info(f"Loading model weights: {model_path}")
    if not os.path.exists(model_path) and model_path == "yolo11n.pt":
        model = YOLO("yolo11n.pt")
    else:
        model = YOLO(model_path)
        
    logger.info(f"Processing source: {source_path}")
    if not os.path.exists(source_path):
        logger.error(f"Source file not found at: {source_path}")
        return
        
    os.makedirs(output_dir, exist_ok=True)
    filename = os.path.basename(source_path)
    output_path = os.path.join(output_dir, f"annotated_{filename}")
    
    # Process based on image vs video source
    is_image = source_path.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".webp"))
    
    if is_image:
        frame = cv2.imread(source_path)
        if frame is None:
            logger.error("Failed to read image source frame.")
            return
            
        results = model(frame, conf=conf_threshold, verbose=False)
        annotated_img = results[0].plot()
        
        cv2.imwrite(output_path, annotated_img)
        logger.info(f"Successfully saved annotated image: {output_path}")
        
    else:
        # Source is video file
        cap = cv2.VideoCapture(source_path)
        if not cap.isOpened():
            logger.error("Failed to open video source feed.")
            return
            
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        frame_count = 0
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
                
            results = model(frame, conf=conf_threshold, verbose=False)
            annotated_frame = results[0].plot()
            writer.write(annotated_frame)
            frame_count += 1
            
        cap.release()
        writer.release()
        logger.info(f"Processed {frame_count} video frames. Output saved to: {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="YOLOv11 Inference Predictor")
    parser.add_argument("--model", type=str, default="yolo11n.pt", help="Path to weights file")
    parser.add_argument("--source", type=str, required=True, help="Path to input image or video file")
    parser.add_argument("--out", type=str, default="runs/predict", help="Directory to save annotated results")
    parser.add_argument("--conf", type=float, default=0.50, help="Confidence threshold limit")
    
    args = parser.parse_args()
    
    run_prediction(
        model_path=args.model,
        source_path=args.source,
        output_dir=args.out,
        conf_threshold=args.conf
    )
