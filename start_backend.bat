@echo off
echo Starting Backend Server with Admin Routes...
cd backend
call venv\Scripts\activate.bat
echo Virtual environment activated
echo Starting FastAPI server on http://localhost:5000
echo Using app.main:app (includes admin routes)
uvicorn app.main:app --reload --host 0.0.0.0 --port 5000
pause
