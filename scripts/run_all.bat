@echo off
echo Starting PPE Safety Platform Seeding and Launch...

:: Activate environment
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)

:: Run database seeder
echo Seeding database...
python scripts/seed_db.py

:: Run verification tests
echo Running pytest verifications...
python -m pytest backend/tests/

:: Launch API and frontends
echo Launching services...
start "FastAPI Backend" cmd /k "python backend/main.py"
start "Streamlit Dashboard" cmd /k "streamlit run dashboard/app.py"
start "React Frontend" cmd /k "cd frontend && npm run dev"

echo Done. Services launched in separate terminals.
