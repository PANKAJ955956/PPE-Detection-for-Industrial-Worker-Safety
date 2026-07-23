# Enterprise PPE Detection for Industrial Worker Safety

Ensuring workplace safety through AI-powered Personal Protective Equipment (PPE) compliance monitoring using YOLOv11 and a real-time safety compliance rule engine.

---

## 🚀 Key Features

- **Object Detection (YOLOv11)**: Detects workers (Person) and identifies protective equipment compliance simultaneously (Helmet, safety vest, safety gloves, safety goggles, safety boots, face shield, mask).
- **Centroid Object Tracking (IoU/Centroid)**: Tracks workers persistently across frames to assign unique IDs (Worker_1, Worker_2, etc.) and prevent duplicate violations.
- **Configurable Safety Engine**: Evaluates worker compliance dynamically based on safety zone rules (SAFE, WARNING, VIOLATION, CRITICAL).
- **Restricted Zone Boundaries (Polygon Zones)**: Checks if workers fall inside custom polygon boundaries before checking compliance.
- **Multi-Channel Alert Dispatcher**: Dispatches instant notifications via Slack webhooks, Telegram bot, SMTP Email (with image attachments), and Twilio SMS / WhatsApp.
- **REST and WebSocket APIs (FastAPI)**: JWT-based authorization access, WebSocket streams for annotated CCTV frames, and historical log reports.
- **Interactive Dashboards**:
  - **React SPA**: State-of-the-art dark themed panel with live socket views, analytics bar charts, and supervisor audit incident resolution forms.
  - **Streamlit App**: Lightweight backup administrative configurator.
- **MLOps & Monitoring**: Integrated Nginx gateway, Prometheus client metrics exporter, and pre-packaged Grafana dashboards.

---

## 📁 Repository Directory Structure

```
PROJECT FILE/
├── backend/                  # FastAPI Application Core
│   ├── config/               # Settings loading (Pydantic settings)
│   ├── core/                 # JWT security, custom exceptions
│   ├── database/             # SQLAlchemy engine & session yields
│   ├── models/               # SQLAlchemy DB schema models
│   ├── repositories/         # Repository Pattern (CRUD query abstractions)
│   ├── services/             # Safety compliance engine, tracking, CV
│   ├── schemas/              # Pydantic schemas validation
│   ├── middleware/           # Cors & Prometheus loggers
│   ├── routers/              # REST & WebSockets controller routers
│   ├── utils/                # PDF report renders
│   └── tests/                # Pytest verification suites
├── frontend/                 # Vite + React.js Client SPA Dashboard
├── dashboard/                # Python Streamlit Admin interface
├── models/                   # AI Preprocessing, YOLOv11 Train & Exporters
├── weights/                  # YOLOv11 weights directory (.pt, .onnx)
├── docker/                   # Nginx reverse proxy & Compose files
├── monitoring/               # Prometheus / Grafana dashboard JSONs
├── deployment/               # Cloud specs & Github Actions CI/CD
└── docs/                     # Project technical specifications
```

---

## ⚡ Quick Start (Local Run)

### Prerequisites
- Python 3.11
- Node.js (v18+)

### 1. Initialize Virtual Environment & Install
```bash
# Setup Virtual Env
python -m venv .venv
.venv\Scripts\activate

# Install backend dependencies
pip install -r backend/requirements.txt
```

### 2. Prepare Mock Data & Run Tests
```bash
# Generate synthetic dataset for YOLO script verifications
python models/dataset_prep.py

# Run testing validation suites
python -m pytest backend/tests/
```

### 3. Start FastAPI Backend API Server
```bash
python backend/main.py
```
- Swagger API Docs: `http://localhost:8000/docs`
- Prometheus Metrics: `http://localhost:8000/metrics`

### 4. Start Streamlit Admin Console
```bash
streamlit run dashboard/app.py
```
- App UI: `http://localhost:8501`

### 5. Launch React Frontend
```bash
cd frontend
npm install
npm run dev
```
- React Console: `http://localhost:3000`

---

## 🐋 Production Deployment (Docker Compose)

To spin up the entire enterprise stack (FastAPI Backend, React client, PostgreSQL DB, Redis broker, Nginx proxy):
```bash
cd docker
docker-compose up -d --build
```
The platform will be accessible under port 80: `http://localhost`.
