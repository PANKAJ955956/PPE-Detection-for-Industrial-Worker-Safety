# Safety Ingestion Flow Diagram

This document illustrates the step-by-step program execution flow inside the **PPE Safety Compliance Engine**.

---

## 📹 Image Frame Ingestion Flow

The following diagram tracks the lifecycle of an image frame as it is processed by the platform.

```mermaid
flowchart TD
    Start([Frame Captured from CCTV Stream]) --> Ingest[Ingest Frame via cv2.VideoCapture]
    Ingest --> Resize[Resize Frame to 640x640 Resolution]
    
    %% YOLO inference
    Resize --> YOLO[Run YOLOv11 Model Inference]
    YOLO --> Extract[Extract Bounding Box Coordinates and Classes]
    
    %% Separate objects
    Extract --> FilterPersons{Class is 'person'?}
    FilterPersons -->|Yes| UpdateTracker[Update Centroid Tracker State]
    FilterPersons -->|No| StorePPE[Store coordinates in PPE Bounding Boxes List]
    
    %% Tracker update
    UpdateTracker --> MapIDs[Assign Persistent Track ID: Worker_N]
    MapIDs --> PolygonTest{In Polygon Zone?}
    
    %% Polygon zone boundary test
    PolygonTest -->|No| IgnoreWorker[Skip safety checks for this worker]
    PolygonTest -->|Yes| ApplyRules[Fetch Zone Compliance Rules from Database]
    
    %% Spatial overlap association check
    StorePPE --> MatchPPE[Perform IoU Spatial Association check]
    ApplyRules --> MatchPPE
    
    MatchPPE --> Eval[Map detected equipment against mandatory rules]
    Eval --> CheckViolations{All mandatory items present?}
    
    %% Status flagging
    CheckViolations -->|Yes| FlagSafe[Flag status as SAFE]
    CheckViolations -->|No| CheckSeverity{Count of missing items?}
    
    CheckSeverity -->|Exactly 1 missing| FlagWarning[Flag status as WARNING]
    CheckSeverity -->|2 or more missing| FlagViolation[Flag status as VIOLATION/CRITICAL]
    
    %% Final actions
    FlagSafe --> LogDB[Save logs to database]
    FlagWarning --> LogDB
    FlagViolation --> SaveFrame[Save image frame to disk]
    
    SaveFrame --> LogDB
    LogDB --> Alert{Status is WARNING/VIOLATION/CRITICAL?}
    Alert -->|Yes| DispatchAlerts[Dispatch Alert emails/SMS/Slack/Telegram]
    Alert -->|No| Done([Complete Process Frame Cycle])
    DispatchAlerts --> Done
```
