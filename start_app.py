#!/usr/bin/env python3
"""
AI Farming Assistant - Application Launcher
Starts backend server and opens the web application
"""

import subprocess
import time
import webbrowser
import sys
import os
from pathlib import Path

def banner(text):
    """Print formatted banner"""
    print("\n" + "=" * 50)
    print(f"  {text}")
    print("=" * 50 + "\n")

def main():
    banner("AI Farming Assistant - Launcher")
    
    # Check current directory
    app_dir = Path(__file__).parent
    os.chdir(app_dir)
    print(f"Working directory: {app_dir}\n")
    
    # Try to install Flask quietly
    print("Checking dependencies...")
    try:
        import flask
        print("✓ Flask is installed")
    except ImportError:
        print("Installing Flask...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "flask", "flask-cors"], 
                      capture_output=True)
        print("✓ Flask installed")
    
    banner("Starting Backend Server")
    print("Backend will run on: http://localhost:5000")
    print("Waiting for backend to start...\n")
    
    # Start backend
    backend_process = subprocess.Popen(
        [sys.executable, "backend.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    # Wait for backend to start
    time.sleep(2)
    
    if backend_process.poll() is not None:
        print("⚠️  Backend failed to start")
        print("The application will use fallback data.\n")
    else:
        print("✓ Backend started successfully!\n")
    
    banner("Starting Frontend Server")
    print("Launching web server on: http://localhost:8000")
    print("Opening application in browser...\n")
    
    # Start frontend server
    frontend_process = subprocess.Popen(
        [sys.executable, "-m", "http.server", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    # Wait a moment for server to start
    time.sleep(1)
    
    # Open in browser
    try:
        webbrowser.open("http://localhost:8000/web-app.html")
        print("✓ Opened application in browser\n")
    except Exception as e:
        print(f"Could not open browser: {e}")
        print("Open http://localhost:8000/web-app.html manually\n")
    
    banner("Application Ready!")
    print("Frontend: http://localhost:8000/web-app.html")
    print("Backend API: http://localhost:5000/health")
    print("\nPress Ctrl+C to stop both servers...\n")
    
    try:
        # Keep running until interrupted
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        backend_process.terminate()
        frontend_process.terminate()
        print("✓ Servers stopped")
        sys.exit(0)

if __name__ == "__main__":
    main()
