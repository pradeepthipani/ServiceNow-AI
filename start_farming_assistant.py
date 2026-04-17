#!/usr/bin/env python
"""
🌾 Farming Assistant Complete Startup Script
Launches both backend API and opens the frontend in default browser
"""

import os
import sys
import time
import subprocess
import webbrowser
from pathlib import Path

def start_farming_assistant():
    """Start the farming assistant system with backend and frontend"""
    
    print("\n" + "="*60)
    print("🌾 AI Farming Assistant - Complete Startup")
    print("="*60 + "\n")
    
    # Get the directory where this script is located
    script_dir = Path(__file__).resolve().parent
    backend_file = script_dir / "backend.py"
    frontend_file = script_dir / "web-app.html"
    
    print(f"📁 Working Directory: {script_dir}")
    print(f"✓ Backend File: {backend_file.name}")
    print(f"✓ Frontend File: {frontend_file.name}")
    
    # Check if files exist
    if not backend_file.exists():
        print(f"❌ Error: {backend_file.name} not found!")
        sys.exit(1)
    if not frontend_file.exists():
        print(f"❌ Error: {frontend_file.name} not found!")
        sys.exit(1)
    
    print("\n" + "="*60)
    print("🚀 Starting Backend Server...")
    print("="*60)
    
    # Start the Flask backend
    try:
        # Use flask module to start the server
        backend_process = subprocess.Popen(
            [sys.executable, "-m", "flask", "--app", "backend", "run", "--host", "0.0.0.0", "--port", "5000"],
            cwd=str(script_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        print("✓ Backend server process started (PID: {})".format(backend_process.pid))
        print("✓ Waiting for server to initialize...")
        
        # Wait a bit for the server to start
        time.sleep(3)
        
        # Check if process is still running
        if backend_process.poll() is not None:
            stdout, stderr = backend_process.communicate()
            print("❌ Backend failed to start!")
            print("STDOUT:", stdout)
            print("STDERR:", stderr)
            sys.exit(1)
        
        print("✓ Backend running on http://localhost:5000")
        
    except Exception as e:
        print(f"❌ Error starting backend: {e}")
        sys.exit(1)
    
    # Wait a bit for server to be ready
    time.sleep(2)
    
    print("\n" + "="*60)
    print("🌐 Opening Frontend in Browser...")
    print("="*60)
    
    try:
        # Open the HTML file in default browser
        frontend_url = frontend_file.as_uri()
        print(f"✓ Opening: {frontend_url}")
        webbrowser.open(frontend_url)
        print("✓ Frontend opened in default browser")
        
    except Exception as e:
        print(f"⚠️  Warning: Could not open browser: {e}")
        print(f"   You can manually open: {frontend_file}")
    
    print("\n" + "="*60)
    print("✅ Farming Assistant Started Successfully!")
    print("="*60)
    print("""
🎯 INSTRUCTIONS:
   1. Backend API is running on http://localhost:5000
   2. Frontend is open in your default browser
   3. The app is ready to use - login or register to start!
   4. Check browser console (F12) for detailed API call logs
   
📝 TROUBLESHOOTING:
   - If you see "Failed to load data": Check browser console (F12)
   - If API calls fail: Ensure backend is running on port 5000
   - Click browser Refresh (F5) to reload the app
   
⏹️  TO STOP: Close the backend terminal window
""")
    
    # Keep the script running to maintain the subprocess
    try:
        print("\n💡 Backend is running. Press Ctrl+C to stop...")
        while True:
            time.sleep(1)
            # Check if backend process died unexpectedly
            if backend_process.poll() is not None:
                print("\n❌ Backend process terminated unexpectedly!")
                break
    except KeyboardInterrupt:
        print("\n\n⏹️  Shutting down...")
        backend_process.terminate()
        try:
            backend_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            backend_process.kill()
        print("✅ Backend stopped")
        sys.exit(0)

if __name__ == "__main__":
    start_farming_assistant()
