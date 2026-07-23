# Architecture Diagram Specification

This document details the System Architecture of the **Enterprise PPE Safety Platform** using Mermaid visual diagrams.

---

## 🏗️ End-to-End System Architecture

The platform follows a clean layer separation architecture, decoupling camera stream ingestion, deep learning inference, compliance scoring, and alerting logic.

```mermaid
graph TD
    %% Compute Nodes
    RTSP[CCTV Camera RTSP Stream] -->|Ingests Frame Buffer| VP[Video Processor / cv2]
    VP -->|Numpy Frame| CV[Computer Vision Service]
    
    subgraph "Computer Vision Layer"
        CV -->|Inference Frame| YOLO[YOLOv11 Object Detector]
        YOLO -->|Worker Bounding Boxes| TR[Worker Bounding Box Tracker]
        TR -->|Persistent ID Match| SZ[Polygon Restricted Zone Test]
    end
    
    SZ -->|Tracked Workers & PPE Boxes| CE[Compliance Rule Engine]
    
    subgraph "Safety Enforcement Core"
        CE -->|Evaluate Zone Rules| CE
        CE -->|Calculate Safety Level| CE
    end
    
    CE -->|SAFE / WARNING / VIOLATION / CRITICAL| DS[Detection Service Routing]
    
    subgraph "Backend API Server (FastAPI)"
        DS -->|Log raw entries| DB[(PostgreSQL Database)]
        DS -->|Image write upload| FS[Static Filesystem Storage]
        DS -->|Dispatch notification task| NT[Alert Dispatch Service]
    end
    
    subgraph "Notification Gateway"
        NT -->|Email SMTP| Mail[Supervisor Inbox]
        NT -->|SMS/WhatsApp| Twilio[Twilio Gateway]
        NT -->|Slack Webhook| Slack[Operations Channel]
        NT -->|Bot Message| Telegram[Security Group]
    end
    
    subgraph "Presentation Layer"
        Client[React.js Client Dashboard] -->|REST HTTP requests| FastAPI[FastAPI Controller]
        Client -->|WebSocket Stream| live[WebSocket Router]
        live -->|Push base64 overlays| Client
    end
```
