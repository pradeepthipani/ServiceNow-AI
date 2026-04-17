@echo off
REM 🌾 AI Farming Assistant - Windows Startup Script
REM Launches backend and frontend together

echo.
echo ============================================================
echo 🌾 AI Farming Assistant - Startup
echo ============================================================
echo.

REM Get the directory where this script is located
setlocal enabledelayedexpansion
cd /d "%~dp0"

echo 📁 Starting from directory: %cd%
echo.

REM Check if backend.py exists
if not exist backend.py (
    echo ❌ Error: backend.py not found!
    pause
    exit /b 1
)

REM Check if web-app.html exists
if not exist web-app.html (
    echo ❌ Error: web-app.html not found!
    pause
    exit /b 1
)

echo ✓ Backend file found: backend.py
echo ✓ Frontend file found: web-app.html
echo.

echo ============================================================
echo 🚀 Starting Backend Server...
echo ============================================================
echo.

REM Start Python Flask app in a new window
start "Farming Assistant Backend" cmd /k python -m flask --app backend run --host 0.0.0.0 --port 5000

REM Wait for backend to start
echo ⏳ Waiting for backend to initialize (3 seconds)...
timeout /t 3 /nobreak

echo.
echo ============================================================
echo 🌐 Opening Frontend...
echo ============================================================
echo.

REM Open the HTML file in default browser
for %%A in ("%cd%\web-app.html") do (
    echo ✓ Opening frontend: %%~fA
    start "" "%%~fA"
)

echo.
echo ============================================================
echo ✅ Farming Assistant Started!
echo ============================================================
echo.
echo 🎯 INSTRUCTIONS:
echo    1. Backend is running in the new window on port 5000
echo    2. Frontend is opening in your default browser
echo    3. Login or Register to start using the app
echo    4. If you see "Failed to load data", check browser console (F12)
echo.
echo ⏹️  TO STOP: Close the Backend window
echo.
pause
