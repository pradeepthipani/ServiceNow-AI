@echo off
REM AI Farming Assistant - Startup Script for Windows

echo.
echo ========================================
echo AI Farming Assistant - Startup
echo ========================================
echo.

REM Go to project directory
cd /d "y:\Hackathon\Mexico\Mexico city\17th Apr\ServiceNow"

echo Checking Python installation...
python --version

echo.
echo Installing dependencies from requirements.txt...
pip install -r requirements.txt

echo.
echo ========================================
echo 🌾 Starting AI Farming Assistant
echo ========================================
echo.
echo Two terminals will open:
echo 1. Backend API (Port 5000)
echo 2. Frontend Server (Port 8000)
echo.

REM Terminal 1: Backend API
start "Backend API - Port 5000" cmd /k "title Backend API && python backend.py"

REM Wait a moment for backend to start
timeout /t 3 /nobreak

REM Terminal 2: Frontend Server
start "Frontend Server - Port 8000" cmd /k "title Frontend Server && python -m http.server 8000"

echo.
echo ========================================
echo ✅ Both servers started!
echo ========================================
echo.
echo Frontend: http://localhost:8000/web-app.html
echo Backend:  http://localhost:5000/health
echo.
echo Demo Credentials:
echo ==================
echo Phone: 9876543210
echo Password: password123
echo.
echo Or create new profile!
echo.
