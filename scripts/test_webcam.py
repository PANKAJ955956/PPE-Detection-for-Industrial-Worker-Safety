import os
import cv2
import time
import sys

# Ensure parent directory is in search path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from computer_vision.cameras.camera_manager import CameraManager

def main():
    print("====================================================")
    print("Local Webcam Ingestion Verification Test")
    print("====================================================")

    # 1. Discovery
    available_indices = CameraManager.scan_local_cameras()
    print(f"Available local camera indices discovered: {available_indices}")
    
    if not available_indices:
        print("Error: No active camera indices found. Ensure webcam is connected.")
        sys.exit(1)
        
    target_idx = available_indices[0]
    print(f"Targeting discovered webcam index: {target_idx}")

    # 2. Capture Setup
    print("Connecting to camera using CAP_DSHOW...")
    cap = cv2.VideoCapture(target_idx, cv2.CAP_DSHOW)
    if not cap.isOpened():
        print("DirectShow failed. Falling back to default capture...")
        cap = cv2.VideoCapture(target_idx)
        
    if not cap.isOpened():
        print(f"Error: Unable to open camera at index {target_idx}.")
        sys.exit(1)
        
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"Webcam stream opened. Resolution: {width}x{height}")
    
    # 3. Read loop
    frame_count = 0
    start_time = time.time()
    os.makedirs("snapshots", exist_ok=True)
    
    print("\nStarting capture. Press 'Q' to quit in GUI view (if GUI is supported).")
    print("Capturing 30 frames for verification...")
    
    try:
        while frame_count < 30:
            ret, frame = cap.read()
            if not ret:
                print("Error: Failed to read frame.")
                break
                
            frame_count += 1
            
            # Draw telemetry overlay
            cv2.putText(
                frame,
                f"Frame: {frame_count} | Size: {width}x{height}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )
            
            # Render to file for validation
            if frame_count == 15:
                snapshot_path = "snapshots/webcam_test.jpg"
                cv2.imwrite(snapshot_path, frame)
                print(f"Saved snapshot verify image to: {snapshot_path}")
                
            # Attempt window display (catches headless environments exceptions)
            try:
                cv2.imshow("Webcam Verification Stream", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("Quit key pressed.")
                    break
            except cv2.error:
                # Silently skip gui render if window cannot open (headless system)
                pass
                
            time.sleep(0.03) # Pacing loop
            
        elapsed = time.time() - start_time
        fps = frame_count / elapsed
        print(f"\nVerification Success: Captured {frame_count} frames in {elapsed:.2f}s (FPS: {fps:.2f})")
        
    finally:
        cap.release()
        try:
            cv2.destroyAllWindows()
        except Exception:
            pass
        print("Camera device released.")

if __name__ == "__main__":
    main()
