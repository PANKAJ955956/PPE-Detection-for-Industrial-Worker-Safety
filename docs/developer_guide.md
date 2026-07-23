# Developer Setup & Extension Guide

This guide details steps to set up the development environment, extend backend layers, and run test suites.

---

## 🛠️ Local Development Environment Setup

### Prerequisites
- Python 3.11
- Node.js (v18+)
- SQLite (Local database default) or MySQL (Production)

### Installation Steps

1. **Virtual Environment Setup**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
2. **Install Dependencies**:
   ```bash
   pip install -r backend/requirements.txt
   ```
3. **Database Seeding**:
   Populate mock workers, cameras, and historical violations using the seeder script:
   ```bash
   python scripts/seed_db.py
   ```
4. **Run Server**:
   ```bash
   python backend/main.py
   ```
   The backend API compiles live Swagger documentation at `http://localhost:8000/docs`.

---

## 🗃️ Extending Database Models

All entities inherit from the SQLAlchemy `Base` model inside `backend/database/database.py`.

To add a new database table:
1. Create a model script under `backend/models/` (e.g. `backend/models/new_model.py`).
2. Register the class inside `backend/models/__init__.py` and `backend/database/base.py` to ensure SQLAlchemy metadata captures it.
3. Drop and recreate tables:
   ```bash
   python -c "from backend.database.database import engine, Base; Base.metadata.drop_all(bind=engine); Base.metadata.create_all(bind=engine)"
   ```

---

## 🔬 Testing Pipelines

The platform runs validations using `pytest`.

### Executing Unit Tests
Run the testing suite from the project root:
```bash
pytest backend/tests/
```
Tests cover:
- **JWT token signatures** (`backend/tests/test_auth.py`).
- **Safety status classifications** (`backend/tests/test_compliance.py`).
- **REST endpoint routing** (`backend/tests/test_api.py`).

### Performance and Load Testing
Run Locust load simulations to verify uvicorn throughput:
```bash
locust -f backend/tests/test_performance.py --headless -u 10 -r 2 --run-time 1m --host http://localhost:8000
```
