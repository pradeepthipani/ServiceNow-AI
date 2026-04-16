"""
Test script to verify the backend API is working
"""

import time
import requests
import json

print("\n" + "="*60)
print("🧪 Testing AI Farming Assistant Backend API")
print("="*60 + "\n")

API_URL = "http://localhost:5000"

# Test 1: Health Check
print("1️⃣  Testing Health Check...")
try:
    response = requests.get(f"{API_URL}/health")
    if response.status_code == 200:
        data = response.json()
        print(f"   ✓ Backend is running!")
        print(f"   ✓ Status: {data.get('status')}")
        print(f"   ✓ AI Model: {data.get('ai_model')}\n")
    else:
        print(f"   ✗ Status code: {response.status_code}\n")
except Exception as e:
    print(f"   ✗ Error: {str(e)}")
    print(f"   → Is the backend running on {API_URL}?\n")
    exit(1)

# Test 2: Location Analysis
print("2️⃣  Testing Location Analysis...")
try:
    payload = {
        "location": "Punjab, India",
        "soil_type": "loamy",
        "farm_size": 25
    }
    response = requests.post(f"{API_URL}/api/analyze-location", json=payload)
    if response.status_code == 200:
        data = response.json()
        if data.get('status') == 'success':
            print(f"   ✓ Location Analysis successful!")
            print(f"   ✓ Response length: {len(str(data.get('analysis')))} chars")
            print(f"   ✓ Response preview:")
            analysis_text = str(data.get('analysis'))[:200]
            print(f"     {analysis_text}...\n")
        else:
            print(f"   ✗ Error: {data.get('message')}\n")
    else:
        print(f"   ✗ Status code: {response.status_code}\n")
except Exception as e:
    print(f"   ✗ Error: {str(e)}\n")

# Test 3: Field Analysis
print("3️⃣  Testing Field Analysis...")
try:
    payload = {
        "field_name": "North Field",
        "crop": "corn",
        "growth_stage": "Week 5-6",
        "current_conditions": {
            "soil_moisture": 40,
            "temperature": 28,
            "soil_ph": 6.5
        }
    }
    response = requests.post(f"{API_URL}/api/analyze-field", json=payload)
    if response.status_code == 200:
        data = response.json()
        if data.get('status') == 'success':
            print(f"   ✓ Field Analysis successful!")
            print(f"   ✓ Field: {data.get('field')}")
            print(f"   ✓ Crop: {data.get('crop')}")
            print(f"   ✓ Response length: {len(str(data.get('analysis')))} chars\n")
        else:
            print(f"   ✗ Error: {data.get('message')}\n")
    else:
        print(f"   ✗ Status code: {response.status_code}\n")
except Exception as e:
    print(f"   ✗ Error: {str(e)}\n")

print("="*60)
print("✅ API Testing Complete!")
print("="*60)
print("\nNext Steps:")
print("1. Open http://localhost:8000/web-app.html in your browser")
print("2. Login with demo credentials:")
print("   - Phone: 9876543210")
print("   - Password: password123")
print("3. Click 'Location AI' or 'Field AI' tabs to test analysis\n")
