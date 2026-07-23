# Database Entity Relationship Diagram (ERD)

This document describes the schema structure of the **PPE Safety Platform** and visualizes relationships between models.

---

## 🗃️ Entity Relationship Schema

The database uses a normalized relational structure to keep records of cameras, zones, workers, raw object detections, compliance violations, and dispatches.

```mermaid
erDiagram
    users {
        int id PK
        string username
        string email
        string password_hash
        string role
        datetime created_at
    }

    zones {
        string id PK
        string name
        string description
        string mandatory_ppe
        string recommended_ppe
        datetime created_at
    }

    cameras {
        string id PK
        string name
        string rtsp_url
        string location
        string zone_id FK
        boolean is_active
        datetime created_at
    }

    workers {
        string id PK
        string name
        string department
        string last_seen_camera FK
        datetime last_seen_time
        boolean is_active
    }

    detections {
        int id PK
        string camera_id FK
        string worker_id FK
        string bbox
        string status
        string equipped_ppe
        string missing_ppe
        float confidence
        datetime timestamp
    }

    violations {
        int id PK
        string camera_id FK
        int detection_id FK
        string worker_id FK
        string zone_id FK
        string missing_ppe
        float compliance_score
        string severity
        string image_path
        boolean is_resolved
        string resolved_by
        string resolution_notes
        datetime timestamp
    }

    alerts {
        int id PK
        int violation_id FK
        string channels_sent
        string message
        string status
        datetime timestamp
    }

    reports {
        int id PK
        string title
        datetime start_date
        datetime end_date
        string file_path
        datetime created_at
    }

    %% Relationships
    zones ||--o{ cameras : "configures"
    cameras ||--o{ detections : "captures"
    workers ||--o{ detections : "identified_in"
    detections ||--o| violations : "escalates_to"
    violations ||--o{ alerts : "triggers"
```
