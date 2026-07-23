import logging
from typing import List, Dict, Any
from backend.app.services.tracking_service import TrackingService

logger = logging.getLogger("ppe_detection.worker_tracker")

class WorkerTracker:
    """
    Worker tracker wrapper. Uses centroid distance matching to associate
    bounding boxes across frames and maps them to persistent padded Track IDs.
    """
    def __init__(self, max_missed_frames: int = 30, distance_threshold: float = 120.0):
        self.tracker = TrackingService(
            max_missed_frames=max_missed_frames,
            distance_threshold=distance_threshold
        )

    def track(self, person_detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Updates tracker state with new bounding boxes.
        Pads track IDs to 3 digits (Worker_001, Worker_002, etc.).
        """
        raw_bboxes = [det["bbox"] for det in person_detections]
        tracked_results = self.tracker.track_workers(raw_bboxes)
        
        formatted_workers = []
        for tr in tracked_results:
            # Parse track integer ID from "Worker_N"
            try:
                track_num = int(tr["track_id"].split("_")[1])
                padded_id = f"Worker_{track_num:03d}"
            except Exception:
                padded_id = tr["track_id"]
                
            formatted_workers.append({
                "track_id": padded_id,
                "bbox": tr["bbox"]
            })
            
        return formatted_workers

    def reset(self) -> None:
        self.tracker.reset()
