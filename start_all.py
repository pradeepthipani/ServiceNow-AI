#!/usr/bin/env python
"""
AI Farming Assistant - Quick Start Script
Starts both frontend and backend servers
"""

import subprocess
import time
import os
import sys

def print_banner():
    print("\n" + "="*60)
    print("🌾 AI FARMING ASSISTANT - QUICK START")
    print("="*60 + "\n")

def print_status():
    print("\n" + "="*60) 
    print("✅ SERVERS STARTING")
    print("="*60 + "\n")
    print("📱 Frontend: http://localhost:8000/web-app.html")
    print("🔌 Backend:  http://localhost:5000")
    print("\nDemo Login:")
    print("  Phone: 9876543210")
    print("  Password: password123")
    print("\n" + "="*60 + "\n")

if __name__ == "__main__":
    print_banner()
    
    # Change to project directory
    project_dir = r"y:\Hackathon\Mexico\Mexico city\17th Apr\ServiceNow"
    os.chdir(project_dir)
    
    print("📂 Project Directory:", os.getcwd())
    
    # Check if backend.py exists
    if not os.path.exists("backend.py"):
        print("❌ backend.py not found!")
        sys.exit(1)
    
    print("\n🚀 Starting Backend API (Port 5000)...")
    print("-" * 60)
    
    try:
        # Start the backend
        result = subprocess.run([sys.executable, "backend.py"], 
                              capture_output=False,
                              timeout=None)
    except KeyboardInterrupt:
        print("\n\n⛔ Shutting down...")
        print("To stop the frontend server, press Ctrl+C in the other terminal.")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)
