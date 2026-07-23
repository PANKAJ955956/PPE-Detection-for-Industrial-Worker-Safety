import math
from typing import List, Dict, Any, Tuple

class Track:
    """
    Represents an active track for a single worker being monitored.
    Tracks age, coordinates, centroids, and missing counters.
    """
    def __init__(self, track_id: int, bbox: List[float]):
        self.track_id = track_id
        self.bbox = bbox
        self.missed_frames = 0
        self.centroid = self.get_centroid(bbox)

    def get_centroid(self, bbox: List[float]) -> Tuple[float, float]:
        """
        Calculates centroid coordinate points of a bounding box.
        """
        return ((bbox[0] + bbox[2]) / 2.0, (bbox[1] + bbox[3]) / 2.0)

    def update(self, bbox: List[float]) -> None:
        """
        Updates the track with a new matched bounding box.
        """
        self.bbox = bbox
        self.centroid = self.get_centroid(bbox)
        self.missed_frames = 0


class TrackingService:
    """
    Centroid tracking system that matches worker coordinates across frames
    to assign persistent identifiers (Worker_1, Worker_2, etc.).
    """
    def __init__(self, max_missed_frames: int = 30, distance_threshold: float = 120.0):
        self.max_missed_frames = max_missed_frames
        self.distance_threshold = distance_threshold
        self.next_id = 1
        self.active_tracks: Dict[int, Track] = {}

    def get_distance(self, c1: Tuple[float, float], c2: Tuple[float, float]) -> float:
        """
        Calculates euclidean distance between two centroids.
        """
        return math.sqrt((c1[0] - c2[0])**2 + (c1[1] - c2[1])**2)

    def reset(self) -> None:
        """
        Resets the tracking state.
        """
        self.next_id = 1
        self.active_tracks.clear()

    def track_workers(self, bboxes: List[List[float]]) -> List[Dict[str, Any]]:
        """
        Updates active tracks with new frame detection bounding boxes.
        Bboxes should be a list of [x1, y1, x2, y2] coordinates representing detected workers.
        Returns a list of tracked workers:
        [{"track_id": "Worker_1", "bbox": [x1, y1, x2, y2]}, ...]
        """
        updated_results = []
        unmatched_detections = list(bboxes)
        
        # Calculate centroids of incoming detections
        detection_centroids = [
            ((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0) for b in bboxes
        ]
        
        # Try to match existing tracks to incoming detections
        for track_id, track in list(self.active_tracks.items()):
            if not unmatched_detections:
                # No detections this frame, increment missed frames
                track.missed_frames += 1
                if track.missed_frames > self.max_missed_frames:
                    del self.active_tracks[track_id]
                continue
                
            # Find closest detection to this track
            best_idx = -1
            best_dist = self.distance_threshold
            
            for idx, det_centroid in enumerate(detection_centroids):
                dist = self.get_distance(track.centroid, det_centroid)
                if dist < best_dist:
                    best_dist = dist
                    best_idx = idx
            
            if best_idx != -1:
                # Match found, update track details
                matched_bbox = unmatched_detections[best_idx]
                track.update(matched_bbox)
                updated_results.append({
                    "track_id": f"Worker_{track_id}",
                    "bbox": matched_bbox
                })
                # Remove matched detection from options
                unmatched_detections.pop(best_idx)
                detection_centroids.pop(best_idx)
            else:
                # No match found, increment missed count
                track.missed_frames += 1
                if track.missed_frames > self.max_missed_frames:
                    del self.active_tracks[track_id]
                    
        # Spawn new tracks for remaining unmatched detections
        for bbox in unmatched_detections:
            new_track = Track(self.next_id, bbox)
            self.active_tracks[self.next_id] = new_track
            updated_results.append({
                "track_id": f"Worker_{self.next_id}",
                "bbox": bbox
            })
            self.next_id += 1
            
        return updated_results
