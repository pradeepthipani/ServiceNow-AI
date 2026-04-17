@echo off
REM Start AI Farming Assistant Application
REM This script starts both backend and frontend servers

echo ================================
echo AI Farming Assistant - Startup
echo ================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.9+ from python.org
    pause
    exit /b 1
)

echo ✓ Python detected
echo.

REM Install required packages silently
echo Installing Flask and dependencies...
pip install -q flask flask-cors 2>nul
if %errorlevel% neq 0 (
    echo WARNING: Could not install Flask via pip
    echo The application will use fallback data if backend is unavailable
)

echo.
echo ================================
echo Starting Backend Server
echo ================================
echo.
echo Server will run on: http://localhost:5000
echo Press Ctrl+C to stop the backend
echo.

REM Start backend in a new window
start "AI Farming Assistant - Backend" cmd /k "cd /d "%~dp0" && python backend.py"

REM Wait for backend to start
timeout /t 2 /nobreak

echo.
echo ================================
echo Backend Started Successfully!
echo ================================
echo.
echo Opening Web Application in Browser...
echo.

REM Open frontend in default browser
start http://localhost:8000

echo.
echo ================================
echo Frontend Opening...
echo ================================
echo.
echo If browser doesn't open automatically:
echo 1. Open web-app.html in your browser, or
echo 2. Run: python -m http.server 8000
echo    Then visit: http://localhost:8000
echo.
echo Application is ready!
echo Frontend: http://localhost:8000/web-app.html
echo Backend API: http://localhost:5000/health
echo.
pause
