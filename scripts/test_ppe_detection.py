import os
import cv2
import time
import sys

# Ensure parent directory is in search path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from computer_vision.cameras.camera_manager import CameraManager
from computer_vision.detection.ppe_detector import PPEDetector
from computer_vision.detection.worker_tracker import WorkerTracker
from computer_vision.detection.ppe_association import PPEAssociation

def main():
    print("====================================================")
    print("Webcam YOLO & PPE Detection Inference Test")
    print("====================================================")

    # 1. Discover local camera
    available_indices = CameraManager.scan_local_cameras()
    if not available_indices:
        print("Error: No active camera indices found.")
        sys.exit(1)
        
    target_idx = available_indices[0]
    print(f"Discovered camera index: {target_idx}")

    # 2. Initialize CV components
    print("Initializing YOLO Model Loader and Detector...")
    detector = PPEDetector()
    tracker = WorkerTracker()
    
    # 3. Capture Setup
    cap = cv2.VideoCapture(target_idx, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap = cv2.VideoCapture(target_idx)
        
    if not cap.isOpened():
        print(f"Error: Unable to open camera.")
        sys.exit(1)
        
    print("Webcam stream started. Reading frames...")
    
    frame_count = 0
    os.makedirs("snapshots", exist_ok=True)
    
    try:
        while frame_count < 15:
            ret, frame = cap.read()
            if not ret:
                break
                
            frame_count += 1
            
            # 4. Run Computer Vision Pipeline
            persons, ppe_list, ppe_configured = detector.detect_objects(frame, conf_threshold=0.35)
            tracked = tracker.track(persons)
            associations = PPEAssociation.associate_ppe(tracked, ppe_list)
            
            # Print frame log summaries
            print(f"\n--- Frame {frame_count} ---")
            print(f"Mode: {'PPE Fine-Tuned' if ppe_configured else 'Person-Only fallback'}")
            print(f"Raw Detections - Persons: {len(persons)} | PPE boxes: {len(ppe_list)}")
            
            for w in associations:
                w_id = w["worker_id"]
                detected_list = w["detected_ppe"]
                print(f"Matched: {w_id} | Detected PPE: {detected_list}")
                
                # Draw worker box
                bbox = [int(v) for v in w["bbox"]]
                cv2.rectangle(frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (255, 0, 0), 2)
                
                label = f"{w_id} | PPE: {', '.join(detected_list) if detected_list else 'None'}"
                cv2.putText(
                    frame,
                    label,
                    (bbox[0], max(15, bbox[1] - 5)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 0, 0),
                    2
                )
                
            # Draw independent PPE boxes for verification
            for item in ppe_list:
                item_bbox = [int(v) for v in item["bbox"]]
                cv2.rectangle(frame, (item_bbox[0], item_bbox[1]), (item_bbox[2], item_bbox[3]), (0, 255, 0), 1)
                cv2.putText(
                    frame,
                    f"{item['class']} {item['confidence']:.2f}",
                    (item_bbox[0], max(12, item_bbox[1] - 3)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.4,
                    (0, 255, 0),
                    1
                )
                
            # Save validation frame
            if frame_count == 10:
                snapshot_path = "snapshots/inference_test.jpg"
                cv2.imwrite(snapshot_path, frame)
                print(f"Saved inference test snapshot: {snapshot_path}")
                
            # Headless safety window display
            try:
                cv2.imshow("Inference Test", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            except Exception:
                pass
                
            time.sleep(0.05)
            
    finally:
        cap.release()
        try:
            cv2.destroyAllWindows()
        except Exception:
            pass
        print("\nTest completed successfully.")

if __name__ == "__main__":
    main()
