@echo off
echo ============================================
echo   Library Management System - Startup
echo ============================================
echo.

REM Check if venv exists, create if not
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Install/upgrade dependencies
echo Installing dependencies...
venv\Scripts\pip install -q fastapi "uvicorn[standard]" sqlalchemy streamlit requests "passlib[bcrypt]" bcrypt python-multipart pandas
echo Dependencies ready.
echo.

REM Seed database
echo Seeding database with sample data...
venv\Scripts\python seed_fast.py
echo.

REM Kill any existing backend on port 8000
echo Stopping any existing backend...
for /f "tokens=5" %%a in ('netstat -aon ^| find ":8000" ^| find "LISTENING"') do taskkill /f /pid %%a 2>nul

REM Start backend in a new window
echo Starting FastAPI backend on port 8000...
start "LMS Backend" cmd /k "venv\Scripts\python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload"
timeout /t 3 /nobreak > nul

REM Start frontend in a new window
echo Starting Streamlit frontend...
start "LMS Frontend" cmd /k "venv\Scripts\streamlit run frontend\app.py --server.port 8501"

echo.
echo ============================================
echo   App:      http://localhost:8501
echo   API Docs: http://localhost:8000/docs
echo   Admin:    admin / admin123
echo   User:     user  / user123
echo ============================================
echo.
echo Both servers started in separate windows.
pause
