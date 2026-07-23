# Safety Violations & Audit Sequence Diagram

This sequence diagram traces the workflow from frame ingestion and compliance failure detection to alert dispatching and final supervisor audit resolution.

---

## 🔁 Event Loop Sequence

The following diagram tracks the lifecycle of an incident.

```mermaid
sequenceDiagram
    autonumber
    actor Worker as Industrial Worker
    participant Cam as CCTV Camera
    participant CV as CV Service (YOLOv11)
    participant Engine as Compliance Engine
    participant DB as SQLite/Postgres DB
    participant Alert as Alert Service
    actor Sup as Plant Supervisor
    participant UI as React.js Web Client

    Worker->>Cam: Enters Camera FOV without Helmet
    Cam->>CV: Streams Live RTSP Video Frame
    CV->>CV: Detects Worker & Missing Helmet
    CV->>Engine: Evaluates Overlaps & Zone Rules
    Engine->>DB: Logs Raw Detection & active Violation (UNRESOLVED)
    Engine->>Alert: Requests Notification Dispatch (Critical Status)
    
    par Multi-Channel Alert Router
        Alert->>Alert: Send Slack Webhook Notification
        Alert->>Alert: Send SMTP Email with attached Frame
        Alert->>Alert: Send Twilio SMS to Supervisor
    end
    
    Sup->>UI: Receives SMS & Opens Portal
    UI->>DB: Fetches active violations list
    DB-->>UI: Returns active violation info
    UI-->>Sup: Displays flashing Red Alert on Dashboard
    Sup->>UI: Clicks "Resolve Action" & submits audit note
    UI->>DB: Submits PUT request: updates is_resolved=True
    DB-->>UI: Confirms database transaction success
    UI-->>Sup: Shows SAFE green compliance status
```
